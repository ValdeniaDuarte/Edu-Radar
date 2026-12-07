
const ARQUIVOS_DADOS = [
    "data/noticias.json",
    "data/historico.json"
];

const buscaHistorico = document.getElementById("buscaHistorico");
const dataInicio = document.getElementById("filtroDataInicio");
const dataFim = document.getElementById("filtroDataFim");
const filtroCategoria = document.getElementById("filtroCategoriaHistorico");
const filtroFonte = document.getElementById("filtroFonteHistorico");
const limparFiltros = document.getElementById("limparFiltrosHistorico");

const grade = document.getElementById("gradeHistorico");
const contador = document.getElementById("contadorHistorico");
const status = document.getElementById("statusHistorico");

let oportunidades = [];

function normalizar(texto) {
    return String(texto || "")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLowerCase()
        .trim();
}

function formatarData(valor) {
    if (!valor) return "Data não informada";

    const data = new Date(valor);

    if (Number.isNaN(data.getTime())) {
        return "Data não informada";
    }

    return data.toLocaleDateString("pt-BR", {
        timeZone: "UTC"
    });
}

function criarElemento(tag, classe, texto) {
    const elemento = document.createElement(tag);

    if (classe) elemento.className = classe;
    if (texto !== undefined) elemento.textContent = texto;

    return elemento;
}

function criarCard(item) {
    const card = criarElemento("article", "card-oportunidade");

    card.appendChild(criarElemento("h3", "", item.titulo));

    if (item.categoria) {
        card.appendChild(
            criarElemento("span", "card-categoria", item.categoria)
        );
    }

    if (item.resumo) {
        card.appendChild(
            criarElemento("p", "card-resumo", item.resumo)
        );
    }

    const informacoes = criarElemento("div", "card-informacoes");

    informacoes.appendChild(
        criarElemento(
            "span",
            "",
            "Publicação: " +
            formatarData(item.publicado_iso || item.publicado)
        )
    );

    if (item.modalidade) {
        informacoes.appendChild(
            criarElemento("span", "", item.modalidade)
        );
    }

    if (item.gratuito === true) {
        informacoes.appendChild(
            criarElemento("span", "gratuito", "Gratuito")
        );
    }

    if (item.tem_bolsa === true) {
        informacoes.appendChild(
            criarElemento("span", "", "Com bolsa")
        );
    }

    if (item.internacional === true) {
        informacoes.appendChild(
            criarElemento("span", "", "Internacional")
        );
    }

    card.appendChild(informacoes);

    if (item.fonte) {
        card.appendChild(
            criarElemento("p", "card-fonte", "Fonte: " + item.fonte)
        );
    }

    const linkNormalizado = validarLink(item.link);

    if (linkNormalizado) {
        const link = document.createElement("a");
        link.className = "card-botao";
        link.textContent = "Consultar oportunidade";
        link.href = linkNormalizado;
        link.target = "_blank";
        link.rel = "noopener noreferrer";

        card.appendChild(link);
    }

    return card;
}

function validarLink(valor) {
    try {
        const url = new URL(valor);

        if (!["http:", "https:"].includes(url.protocol)) {
            return "";
        }

        return url.href;
    } catch {
        return "";
    }
}

function preencherFontes() {
    const fontes = [
        ...new Set(
            oportunidades
                .map(item => item.fonte)
                .filter(Boolean)
        )
    ].sort((a, b) => a.localeCompare(b, "pt-BR"));

    filtroFonte.replaceChildren();

    const primeiraOpcao = document.createElement("option");
    primeiraOpcao.value = "";
    primeiraOpcao.textContent = "Todas as fontes";
    filtroFonte.appendChild(primeiraOpcao);

    fontes.forEach(fonte => {
        const opcao = document.createElement("option");
        opcao.value = fonte;
        opcao.textContent = fonte;
        filtroFonte.appendChild(opcao);
    });
}

function filtrarOportunidades() {
    const termo = normalizar(buscaHistorico.value);
    const categoria = filtroCategoria.value;
    const fonte = filtroFonte.value;
    const inicio = dataInicio.value;
    const fim = dataFim.value;

    if (inicio && fim && inicio > fim) {
        status.textContent =
            "A data inicial não pode ser posterior à data final.";

        contador.textContent = "0 oportunidades";
        grade.replaceChildren();
        return;
    }

    const filtradas = oportunidades.filter(item => {
        const texto = normalizar(
            `${item.titulo} ${item.resumo} ${item.fonte}`
        );

        if (termo && !texto.includes(termo)) return false;
        if (categoria && item.categoria !== categoria) return false;
        if (fonte && item.fonte !== fonte) return false;

        const data = (
            item.publicado_iso || item.publicado || ""
        ).slice(0, 10);

        if (inicio && (!data || data < inicio)) return false;
        if (fim && (!data || data > fim)) return false;

        return true;
    });

    grade.replaceChildren();

    filtradas.forEach(item => {
        grade.appendChild(criarCard(item));
    });

    contador.textContent =
        filtradas.length === 1
            ? "1 oportunidade encontrada"
            : `${filtradas.length} oportunidades encontradas`;

    status.textContent = filtradas.length
        ? "Resultados do arquivo de oportunidades."
        : "Nenhuma oportunidade encontrada com esses filtros.";
}

function limparTudo() {
    buscaHistorico.value = "";
    dataInicio.value = "";
    dataFim.value = "";
    filtroCategoria.value = "";
    filtroFonte.value = "";

    filtrarOportunidades();
}

async function carregarArquivo(caminho) {
    const resposta = await fetch(
        `${caminho}?t=${Date.now()}`,
        { cache: "no-store" }
    );

    if (!resposta.ok) {
        throw new Error(`Não foi possível carregar ${caminho}`);
    }

    const dados = await resposta.json();

    if (Array.isArray(dados)) return dados;

    if (Array.isArray(dados.noticias)) {
        return dados.noticias;
    }

    return [];
}

async function carregarHistorico() {
    try {
        status.textContent = "Carregando oportunidades...";

        const resultados = await Promise.all(
            ARQUIVOS_DADOS.map(caminho => carregarArquivo(caminho))
        );

        const todas = resultados.flat();

        // Junta os dois arquivos e elimina registros com o mesmo link.
        const registros = new Map();

        todas.forEach(item => {
            if (!item || typeof item !== "object") return;

            const link = validarLink(item.link);
            if (!link) return;

            const anterior = registros.get(link) || {};
            registros.set(link, { ...anterior, ...item, link });
        });

        oportunidades = [...registros.values()];

        oportunidades.sort((a, b) => {
            const dataA = Date.parse(a.publicado_iso || a.publicado || "") || 0;
            const dataB = Date.parse(b.publicado_iso || b.publicado || "") || 0;

            return dataB - dataA;
        });

        preencherFontes();
        filtrarOportunidades();

    } catch (erro) {
        console.error("Erro ao carregar oportunidades:", erro);

        grade.replaceChildren();
        contador.textContent = "Dados indisponíveis";

        status.textContent =
            "Não foi possível carregar os arquivos de oportunidades. Verifique se o coletor já gerou os arquivos JSON.";
    }
}

buscaHistorico.addEventListener("input", filtrarOportunidades);
dataInicio.addEventListener("change", filtrarOportunidades);
dataFim.addEventListener("change", filtrarOportunidades);
filtroCategoria.addEventListener("change", filtrarOportunidades);
filtroFonte.addEventListener("change", filtrarOportunidades);
limparFiltros.addEventListener("click", limparTudo);

carregarHistorico();
