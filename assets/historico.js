
const ARQUIVO_HISTORICO = "data/historico.json";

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

function escaparTexto(elemento, texto) {
    elemento.textContent = texto || "";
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

    if (classe) {
        elemento.className = classe;
    }

    if (texto !== undefined) {
        escaparTexto(elemento, texto);
    }

    return elemento;
}

function criarCard(item) {
    const card = criarElemento("article", "card-oportunidade");

    const titulo = criarElemento("h3", "", item.titulo);
    card.appendChild(titulo);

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
            "Publicação: " + formatarData(item.publicado_iso || item.publicado)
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

    const link = document.createElement("a");
    link.className = "card-botao";
    link.textContent = "Consultar oportunidade";
    link.href = item.link;
    link.target = "_blank";
    link.rel = "noopener noreferrer";

    card.appendChild(link);

    return card;
}

function preencherFontes() {
    const fontes = [
        ...new Set(
            oportunidades
                .map(item => item.fonte)
                .filter(Boolean)
        )
    ].sort((a, b) => a.localeCompare(b, "pt-BR"));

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
        status.textContent = "A data inicial não pode ser posterior à data final.";
        contador.textContent = "0 oportunidades";
        grade.replaceChildren();
        return;
    }

    const filtradas = oportunidades.filter(item => {
        const texto = normalizar(
            `${item.titulo} ${item.resumo} ${item.fonte}`
        );

        if (termo && !texto.includes(termo)) {
            return false;
        }

        if (categoria && item.categoria !== categoria) {
            return false;
        }

        if (fonte && item.fonte !== fonte) {
            return false;
        }

        const data = item.publicado_iso || item.publicado || "";

        if (inicio && (!data || data.slice(0, 10) < inicio)) {
            return false;
        }

        if (fim && (!data || data.slice(0, 10) > fim)) {
            return false;
        }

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
        ? "Resultados do arquivo histórico."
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

async function carregarHistorico() {
    try {
        status.textContent = "Carregando oportunidades do histórico...";

        const resposta = await fetch(
            `${ARQUIVO_HISTORICO}?t=${Date.now()}`,
            { cache: "no-store" }
        );

        if (!resposta.ok) {
            throw new Error("Não foi possível acessar o histórico.");
        }

        const dados = await resposta.json();

        oportunidades = Array.isArray(dados)
            ? dados
            : Array.isArray(dados.noticias)
                ? dados.noticias
                : [];

        // Considera somente os registros com data nos últimos 90 dias
        // anteriores à data atual, conforme a proposta do arquivo.
        const hoje = new Date();
        const limite = new Date(hoje);
        limite.setDate(limite.getDate() - 90);

        const inicioISO = limite.toISOString().slice(0, 10);
        const hojeISO = hoje.toISOString().slice(0, 10);

        oportunidades = oportunidades.filter(item => {
            const data = item.publicado_iso || item.publicado || "";

            if (!data) return false;

            const dia = data.slice(0, 10);

            return dia >= inicioISO && dia <= hojeISO;
        });

        preencherFontes();
        filtrarOportunidades();

    } catch (erro) {
        console.error("Erro ao carregar histórico:", erro);

        grade.replaceChildren();
        contador.textContent = "Histórico indisponível";
        status.textContent =
            "Não foi possível carregar o histórico. Verifique se o arquivo data/historico.json já foi gerado pelo coletor.";
    }
}

buscaHistorico.addEventListener("input", filtrarOportunidades);
dataInicio.addEventListener("change", filtrarOportunidades);
dataFim.addEventListener("change", filtrarOportunidades);
filtroCategoria.addEventListener("change", filtrarOportunidades);
filtroFonte.addEventListener("change", filtrarOportunidades);
limparFiltros.addEventListener("click", limparTudo);

carregarHistorico();
