/* Frete da 3DOn. A mesma conta roda no navegador (página de produto e carrinho) e no servidor (/api/checkout).
   Valores: site/dados/frete.json. O gerador junta este arquivo em /loja/produtos.js. */
(function (g) {
  var no = typeof module === 'object' && module.exports;
  var T = no ? require('../dados/frete.json') : g.FR3D;
  /* começo do CEP (5 números) de cada estado, segundo os Correios */
  var F = [[1000, 19999, 'SP'], [20000, 28999, 'RJ'], [29000, 29999, 'ES'], [30000, 39999, 'MG'], [40000, 48999, 'BA'], [49000, 49999, 'SE'], [50000, 56999, 'PE'], [57000, 57999, 'AL'],
    [58000, 58999, 'PB'], [59000, 59999, 'RN'], [60000, 63999, 'CE'], [64000, 64999, 'PI'], [65000, 65999, 'MA'], [66000, 68899, 'PA'], [68900, 68999, 'AP'], [69000, 69299, 'AM'], [69300, 69399, 'RR'],
    [69400, 69899, 'AM'], [69900, 69999, 'AC'], [70000, 72799, 'DF'], [72800, 72999, 'GO'], [73000, 73699, 'DF'], [73700, 76799, 'GO'], [76800, 76999, 'RO'], [77000, 77999, 'TO'], [78000, 78899, 'MT'],
    [79000, 79999, 'MS'], [80000, 87999, 'PR'], [88000, 89999, 'SC'], [90000, 99999, 'RS']];
  function uf(cep) {
    var d = String(cep || '').replace(/\D/g, ''); if (d.length !== 8) return '';
    var n = +d.slice(0, 5); for (var i = 0; i < F.length; i++) if (n >= F[i][0] && n <= F[i][1]) return F[i][2]; return '';
  }
  function local(cep) { var n = +String(cep || '').replace(/\D/g, ''); return n >= 39800000 && n <= 39804999; }
  /* compra: soma dos produtos; pecas: quantidade de peças */
  function calcula(cep, compra, pecas) {
    var u = uf(cep); if (!u) return null;
    if (local(cep)) return { uf: u, local: true, preco: 0, gratis: true, falta: 0, meta: 0, prazo: [1, T.producao] };
    for (var k in T.faixas) {
      var x = T.faixas[k]; if (x.ufs.indexOf(u) < 0) continue;
      var kg = Math.max(1, Math.ceil(Math.max(1, pecas || 1) * T.peso_kg - 1e-9));
      var p = Math.round((Math.ceil(x.preco * (1 + T.acrescimo * (kg - 1)) - 1e-9) - 0.1) * 100) / 100;
      var zera = !!x.gratis && compra >= x.gratis;
      return { uf: u, local: false, preco: zera ? 0 : p, gratis: zera, meta: x.gratis || 0, falta: x.gratis && !zera ? Math.round((x.gratis - compra) * 100) / 100 : 0, prazo: [x.dias[0] + 1, x.dias[1] + T.producao] };
    }
    return null;
  }
  var api = { uf: uf, calcula: calcula, tabela: T };
  if (no) module.exports = api; else g.FRETE = api;
})(typeof window === 'undefined' ? globalThis : window);
