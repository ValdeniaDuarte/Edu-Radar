

/* =========================================================
   EDU RADAR 2.0
   Busca, filtros e exibição de oportunidades educacionais
   ========================================================= */

const ARQUIVO_DADOS = "data/noticias.json";

// Elementos da página
const busca = document.getElementById("busca");
const filtroCategoria = document.getElementById("filtroCategoria");
const filtroModalidade = document.getElementById("filtroModalidade");
const filtroGratuito = document.getElementById("filtroGratuito");
const filtroFonte = document.getElementById("filtroFonte");
const botaoLimpar = document.getElementById("limparFiltros");

const grade = document.getElementById("grade");
const statusAtualizacao = document.getElementById("statusAtualizacao");
const contadorResultados = document.getElementById("contadorResultados");

let oportunidades = [];


/* =========================================================
   1. NORMALIZAÇÃO DE TEXTO
   ========================================================= */

function normalizarTexto(texto) {
  return String(texto || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim();
}


/* =========================================================
   2. FORMATAÇÃO DE DATA
   ========================================================= */

function formatarData(valor) {
  if (!valor) {
    return "Data não informada";
  }

  const data = new Date(valor);

  if (Number.isNaN(data.getTime())) {
    return "Data não informada";
  }

  return data.toLocaleDateString("pt-BR", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    timeZone: "UTC"
  });
}


function formatarAtualizacao(valor) {
  if (!valor) {
    return "Atualização não informada";
  }

  const data = new Date(valor);

  if (Number.isNaN(data.getTime())) {
    return "Atualização não informada";
  }

  return "Atualizado em " + data.toLocaleString("pt-BR", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "America/Fortaleza"
  });
}


/* =========================================================
   3. SEGURANÇA DOS LINKS
   ========================================================= */

function validarLink(valor) {
  try {
    const url = new URL(valor);

    if (url.protocol !== "https:" && url.protocol !== "http:") {
      return null;
    }

    return url.href;
  } catch {
    return null;
  }
}


/* =========================================================
   4. CRIAÇÃO DE ELEMENTOS
   ========================================================= */

function criarElemento(tag, classe, texto) {
  const elemento = document.createElement(tag);

  if (classe) {
    elemento.className = classe;
  }

  if (texto !== undefined && texto !== null) {
    elemento.textContent = texto;
  }

  return elemento;
}


/* =========================================================
   5. PREPARAÇÃO DOS DADOS
   ========================================================= */

function prepararOportunidade(item) {
  return {
    ...item,

    titulo: String(item.titulo || "Oportunidade sem título"),

    resumo: String(item.resumo || "Consulte a publicação original para mais informações."),

    fonte: String(item.fonte || "Fonte não informada"),

    categoria: String(
      item.categoria || "Outras oportunidades educacionais"
    ),

    modalidade: String(
      item.modalidade || "Não informada"
    ),

    gratuito: item.gratuito === true,

    publicado_iso: item.publicado_iso || item.publicado || ""
  };
}


/* =========================================================
   6. PREENCHIMENTO DOS FILTROS
   ========================================================= */

function preencherFiltro(elemento, valores, textoPadrao) {
  if (!elemento) return;

  const valorAnterior = elemento.value;

  elemento.replaceChildren();

  const opcaoInicial = document.createElement("option");
  opcaoInicial.value = "";
  opcaoInicial.textContent = textoPadrao;

  elemento.appendChild(opcaoInicial);

  const valoresOrdenados = [...new Set(valores)]
    .filter(Boolean)
    .sort((a, b) => a.localeCompare(b, "pt-BR"));

  valoresOrdenados.forEach(valor => {
    const opcao = document.createElement("option");

    opcao.value = valor;
    opcao.textContent = valor;

    elemento.appendChild(opcao);
  });

  if (valoresOrdenados.includes(valorAnterior)) {
    elemento.value = valorAnterior;
  }
}


function atualizarFiltros() {
  preencherFiltro(
    filtroCategoria,
    oportunidades.map(item => item.categoria),
    "Todas as categorias"
  );

  preencherFiltro(
    filtroFonte,
    oportunidades.map(item => item.fonte),
    "Todas as fontes"
  );
}


/* =========================================================
   7. CONSTRUÇÃO DOS CARTÕES
   ========================================================= */

function criarCartao(item) {
  const cartao = criarElemento("article", "card-oportunidade");

  const categoria = criarElemento(
    "span",
    "card-categoria",
    item.categoria
  );

  const titulo = criarElemento("h3", "", item.titulo);

  const resumo = criarElemento("p", "", item.resumo);

  const informacoes = criarElemento("div", "card-informacoes");

  const modalidade = criarElemento(
    "span",
    "",
    item.modalidade
  );

  const gratuidade = criarElemento(
    "span",
    item.gratuito ? "gratuito" : "",
    item.gratuito ? "Gratuito" : "Gratuidade não confirmada"
  );

  const data = criarElemento(
    "span",
    "",
    formatarData(item.publicado_iso)
  );

  informacoes.append(
    modalidade,
    gratuidade,
    data
  );

  if (item.tem_bolsa === true) {
    informacoes.appendChild(
      criarElemento("span", "", "Bolsa")
    );
  }

  if (item.internacional === true) {
    informacoes.appendChild(
      criarElemento("span", "", "Internacional")
    );
  }

  const fonte = criarElemento(
    "div",
    "card-fonte",
    "Fonte: " + item.fonte
  );

  const link = validarLink(item.link);

  cartao.append(
    categoria,
    titulo,
    resumo,
    informacoes,
    fonte
  );

  if (link) {
    const botao = criarElemento(
      "a",
      "card-botao",
      "Consultar oportunidade"
    );

    botao.href = link;
    botao.target = "_blank";
    botao.rel = "noopener noreferrer";

    cartao.appendChild(botao);
  } else {
    const aviso = criarElemento(
      "span",
      "card-fonte",
      "Link original indisponível."
    );

    cartao.appendChild(aviso);
  }

  return cartao;
}


/* =========================================================
   8. APLICAÇÃO DOS FILTROS
   ========================================================= */

function aplicarFiltros() {
  const termo = normalizarTexto(busca?.value);
  const categoriaSelecionada = filtroCategoria?.value || "";
  const modalidadeSelecionada = filtroModalidade?.value || "";
  const gratuidadeSelecionada = filtroGratuito?.value || "";
  const fonteSelecionada = filtroFonte?.value || "";

  const filtradas = oportunidades.filter(item => {

    const textoPesquisa = normalizarTexto([
      item.titulo,
      item.resumo,
      item.fonte,
      item.categoria,
      item.modalidade
    ].join(" "));

    const correspondeBusca =
      !termo || textoPesquisa.includes(termo);

    const correspondeCategoria =
      !categoriaSelecionada ||
      item.categoria === categoriaSelecionada;

    const correspondeModalidade =
      !modalidadeSelecionada ||
      item.modalidade === modalidadeSelecionada;

    const correspondeGratuidade =
      !gratuidadeSelecionada ||
      (gratuidadeSelecionada === "sim" && item.gratuito === true) ||
      (gratuidadeSelecionada === "nao" && item.gratuito === false);

    const correspondeFonte =
      !fonteSelecionada ||
      item.fonte === fonteSelecionada;

    return (
      correspondeBusca &&
      correspondeCategoria &&
      correspondeModalidade &&
      correspondeGratuidade &&
      correspondeFonte
    );
  });

  exibirOportunidades(filtradas);
}


/* =========================================================
   9. EXIBIÇÃO DOS RESULTADOS
   ========================================================= */

function exibirOportunidades(lista) {
  grade.replaceChildren();

  if (contadorResultados) {
    contadorResultados.textContent =
      lista.length + (lista.length === 1
        ? " oportunidade encontrada"
        : " oportunidades encontradas");
  }

  if (lista.length === 0) {
    const mensagem = criarElemento(
      "div",
      "sem-resultados",
      "Nenhuma oportunidade encontrada. Experimente alterar os filtros ou a busca."
    );

    grade.appendChild(mensagem);
    return;
  }

  const fragmento = document.createDocumentFragment();

  lista.forEach(item => {
    fragmento.appendChild(criarCartao(item));
  });

  grade.appendChild(fragmento);
}


/* =========================================================
   10. LIMPAR FILTROS
   ========================================================= */

function limparFiltros() {
  if (busca) busca.value = "";
  if (filtroCategoria) filtroCategoria.value = "";
  if (filtroModalidade) filtroModalidade.value = "";
  if (filtroGratuito) filtroGratuito.value = "";
  if (filtroFonte) filtroFonte.value = "";

  aplicarFiltros();
}


/* =========================================================
   11. CARREGAMENTO DOS DADOS
   ========================================================= */

async function carregarOportunidades() {
  try {
    if (statusAtualizacao) {
      statusAtualizacao.textContent = "Buscando oportunidades...";
    }

    const resposta = await fetch(
      ARQUIVO_DADOS + "?t=" + Date.now(),
      { cache: "no-store" }
    );

    if (!resposta.ok) {
      throw new Error("Não foi possível acessar os dados.");
    }

    const dados = await resposta.json();

    if (!Array.isArray(dados.noticias)) {
      throw new Error("O formato do arquivo de oportunidades é inválido.");
    }

    oportunidades = dados.noticias.map(prepararOportunidade);

    atualizarFiltros();

    aplicarFiltros();

    if (statusAtualizacao) {
      statusAtualizacao.textContent =
        formatarAtualizacao(dados.atualizado_em);
    }

  } catch (erro) {
    console.error("Erro ao carregar o Edu Radar:", erro);

    grade.replaceChildren();

    const mensagem = criarElemento(
      "div",
      "erro-carregamento",
      "Não foi possível carregar as oportunidades. Tente novamente mais tarde."
    );

    grade.appendChild(mensagem);

    if (statusAtualizacao) {
      statusAtualizacao.textContent = "Falha ao carregar informações.";
    }

    if (contadorResultados) {
      contadorResultados.textContent = "";
    }
  }
}


/* =========================================================
   12. EVENTOS DOS FILTROS
   ========================================================= */

if (busca) {
  busca.addEventListener("input", aplicarFiltros);
}

if (filtroCategoria) {
  filtroCategoria.addEventListener("change", aplicarFiltros);
}

if (filtroModalidade) {
  filtroModalidade.addEventListener("change", aplicarFiltros);
}

if (filtroGratuito) {
  filtroGratuito.addEventListener("change", aplicarFiltros);
}

if (filtroFonte) {
  filtroFonte.addEventListener("change", aplicarFiltros);
}

if (botaoLimpar) {
  botaoLimpar.addEventListener("click", limparFiltros);
}


/* =========================================================
   13. INICIALIZAÇÃO
   ========================================================= */

carregarOportunidades();
