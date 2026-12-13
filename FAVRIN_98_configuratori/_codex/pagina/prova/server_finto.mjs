import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';

// Dati dimostrativi, separati dal configuratore.
const famiglie = [
  { sigla: 'NU', nome: 'Nastro elevatore NU', disponibile: true },
  { sigla: 'COC', nome: 'Coclea COC', disponibile: true },
  { sigla: 'VS', nome: 'Vasca a coclea VS', disponibile: true }
];
const parametri = [
  { gruppo: 'Misure', nome: 'larghezza', etichetta: 'Larghezza palette', tipo: 'scelta', unita: 'mm', predefinito: 500, ammessi: [350, 500, 650] },
  { gruppo: 'Misure', nome: 'interasse', etichetta: 'Interasse tamburi', tipo: 'intero', unita: 'mm', predefinito: 5000, minimo: 500, passo: 1 },
  { gruppo: 'Motore e quadro', nome: 'potenza', etichetta: 'Potenza motore', tipo: 'scelta', unita: 'kW', predefinito: 'auto', ammessi: ['auto', 1.5, 2.2] },
  { gruppo: 'Motore e quadro', nome: 'quadro', etichetta: 'Quadro elettrico', tipo: 'scelta', predefinito: 'on', ammessi: [['on', 'ON-OFF con fungo'], ['no', 'nessuno']] },
  { gruppo: 'Motore e quadro', nome: 'variatore', etichetta: 'Variatore meccanico di velocità', tipo: 'si_no', predefinito: true },
  { gruppo: 'Carico e scarico', nome: 'tramoggia', etichetta: 'Tramoggia di carico', tipo: 'scelta', predefinito: 'Tramoggia maggiorata', ammessi: ['Tramoggia maggiorata', 'Standard'] },
  { gruppo: 'Carico e scarico', nome: 'scarico', etichetta: 'Scarico', tipo: 'scelta', predefinito: 'tramoggia di scarico', ammessi: ['tramoggia di scarico', 'libero'] },
  { gruppo: 'Struttura', nome: 'cavalletto', etichetta: 'Cavalletto', tipo: 'scelta', predefinito: 'Cavalletto con ruote e cilindro idraulico', ammessi: ['Cavalletto con ruote e cilindro idraulico', 'Fisso'] },
  { gruppo: 'Struttura', nome: 'sgancio', etichetta: 'Sgancio rapido tamburo motore', tipo: 'si_no', predefinito: false },
  { gruppo: 'Accessori', nome: 'fondo', etichetta: 'Fondo drenante apribile 2000x1400', tipo: 'si_no', predefinito: false },
  { gruppo: 'Accessori', nome: 'probo', etichetta: 'Proboscide di scarico in PVC', tipo: 'si_no', predefinito: true },
  { gruppo: 'Offerta', nome: 'quantita', etichetta: 'Quantità', tipo: 'intero', predefinito: 1, minimo: 1, passo: 1 },
  { gruppo: 'Offerta', nome: 'offerta', etichetta: 'Numero offerta', tipo: 'testo', predefinito: 'esempio' }
];
const stati = ['confermato', 'dedotto', 'da trovare', 'stima', 'da confermare'];
const componenti = ['Motore elettrico trifase', 'Albero di rinvio inox', 'Vite a testa esagonale', 'Kit supporto rulli', 'Carter protezione trasmissione'];
const distinta = Array.from({ length: 87 }, (_, i) => ({
  pos: i + 1, gruppo: ['Motorizzazione', 'Carpenteria', 'Struttura'][i % 3],
  codice: i % 9 === 2 ? '' : 'CMP-100' + i, descrizione: componenti[i % 5], um: 'pz',
  qta: i % 4 + 1, prezzo: i % 9 === 2 ? null : 22.75 + i, importo: i % 9 === 2 ? null : (22.75 + i) * (i % 4 + 1),
  stato: stati[i % 5], fonte: 'Anagrafica componenti di prova', fonte_prezzo: i % 9 === 2 ? '' : 'Prezzo di prova'
}));

function risultato({ famiglia, parametri }) {
  const nome = famiglie.find(f => f.sigla === famiglia).nome;
  const consuntivo = { mediana: 2900, p25: 2100, p75: 3400 };
  return {
    famiglia, titolo: nome + ' ' + parametri.larghezza + 'x' + parametri.interasse,
    codice_macchina: famiglia + '-CFG-' + parametri.larghezza + 'x' + parametri.interasse,
    avvisi: ['Verificare il codice del kit centrale e del telaio (dati di prova).',
      'Potenza motore verificata sulle specifiche della configurazione di prova.'],
    copertura: { righe: distinta.length, per_stato: Object.fromEntries(stati.map(s => [s, distinta.filter(r => r.stato === s).length])) },
    listino: {
      totale: 11695, netto_foglio: 9941, sconto_foglio_pct: 15, quantita: 1,
      righe: [{ voce: 'Macchina base', qta: 1, prezzo: 11210, importo: 11210 },
        { voce: 'Accessori', qta: 1, prezzo: 485, importo: 485 }],
      per_canale: [{ canale: 'Vendita diretta', rapporto: .85, prezzo: 9941, voci: 15, nota: 'Dati di prova' }],
      note: ['Valori fittizi per la verifica grafica.']
    },
    costo_acquisto: 4350, ore_stimate: 13.9, costo_lavoro: 973, tariffa_oraria: 70, costo_totale: 5323,
    prezzo_stimato: { valore: 10125, metodo: 'stima di prova' }, distinta,
    confronto_consuntivi: { commesse: 24, materiali: consuntivo, rapportini: consuntivo, servizi: consuntivo, venduto: consuntivo },
    url_png: Array.from({ length: famiglia === 'NU' ? 4 : 1 }, (_, i) => '/file/foglio-' + (i + 1) + '.png'),
    url_dxf: '/file/prova.dxf', url_csv: '/file/prova.csv', url_testo: '/file/prova.txt',
    testo_offerta: 'N°01 ' + nome + ' in acciaio inox.\nDimensioni di prova: ' + parametri.larghezza + ' × ' + parametri.interasse + ' mm.\n\nPrezzo: 10.125 € + IVA'
  };
}

const pagina = new URL('../pagina.html', import.meta.url);
const fogli = await Promise.all([1, 2, 3, 4].map(i => readFile(new URL('./dati/foglio-' + i + '.png', import.meta.url))));
const server = createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  const invia = (tipo, corpo, codice = 200) => {
    res.writeHead(codice, { 'Content-Type': tipo, 'Cache-Control': 'no-store' });
    res.end(corpo);
  };
  const json = (obj, codice) => invia('application/json; charset=utf-8', JSON.stringify(obj), codice);
  try {
    if (url.pathname === '/') return invia('text/html; charset=utf-8', await readFile(pagina));
    if (url.pathname === '/api/famiglie') return json(famiglie);
    if (url.pathname === '/api/parametri') return json({ sigla: url.searchParams.get('f'), parametri });
    if (url.pathname === '/api/configura' && req.method === 'POST') {
      const chunks = [];
      for await (const chunk of req) chunks.push(chunk);
      return json(risultato(JSON.parse(Buffer.concat(chunks).toString('utf8'))));
    }
    const foglio = url.pathname.match(/^\/file\/foglio-([1-4])\.png$/);
    if (foglio) return invia('image/png', fogli[Number(foglio[1]) - 1]);
    if (['/file/prova.dxf', '/file/prova.csv', '/file/prova.txt'].includes(url.pathname)) {
      return invia('text/plain; charset=utf-8', 'File dimostrativo');
    }
    return json({ errore: 'File non trovato' }, 404);
  } catch (e) {
    return json({ errore: e.message }, 400);
  }
});
server.listen(Number(process.env.PORTA_PROVA || 8898), '127.0.0.1', () => {
  console.log('Server finto su http://127.0.0.1:' + server.address().port);
});
