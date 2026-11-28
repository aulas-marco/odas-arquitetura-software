import { test } from 'node:test';
import assert from 'node:assert/strict';
import { temCaptura, textoAvisoCaptura, avisoCaptura } from '../../motor/nucleo.mjs';

const captura = { data: '28/11/2026', ambiente: 'Docker 29.5.2 com Colima, Kong 3.9.1' };

test('temCaptura detecta a origem capturado', () => {
  assert.equal(temCaptura([{ origem: 'executado' }, { origem: 'capturado' }]), true);
  assert.equal(temCaptura([{ origem: 'executado' }]), false);
  assert.equal(temCaptura(undefined), false);
});

test('texto do aviso cita data e ambiente', () => {
  assert.equal(textoAvisoCaptura(captura),
    'Saída emulada a partir de uma execução real registrada em 28/11/2026 (Docker 29.5.2 com Colima, Kong 3.9.1). Com Docker instalado, rode o comando no seu computador e compare.');
});

test('aviso só existe com origem capturado e captura completa', () => {
  const doc = { createElement: (tag) => ({ tag, attrs: {}, children: [], setAttribute(k, v) { this.attrs[k] = v; }, append(...f) { this.children.push(...f); }, addEventListener() {}, set textContent(t) { this.texto = t; } }), createTextNode: (t) => ({ texto: t }) };
  assert.equal(avisoCaptura(doc, [{ origem: 'executado' }], captura), null);
  assert.equal(avisoCaptura(doc, [{ origem: 'capturado' }], undefined), null);
  const el = avisoCaptura(doc, [{ origem: 'capturado' }], captura);
  assert.equal(el.attrs.role, 'note');
  assert.match(el.attrs.class, /faixa--captura/);
  assert.match(el.children[2].texto, /Saída emulada a partir de uma execução real/);
});
