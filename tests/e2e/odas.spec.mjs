import { test, expect } from '@playwright/test';

const ODAS = ['oda-01', 'oda-02', 'oda-03', 'oda-04', 'oda-05', 'oda-06', 'oda-07', 'oda-08', 'oda-09', 'oda-10', 'oda-11', 'oda-12', 'oda-13'];
const ABAS = ['objetivo', 'conceitos', 'laboratorio', 'verificacao'];

function vigiarErros(page) {
  const erros = [];
  page.on('pageerror', (e) => erros.push(e.message));
  return erros;
}

for (const oda of ODAS) {
  test(`${oda}: quatro abas e nenhum bloco com erro`, async ({ page }) => {
    const erros = vigiarErros(page);
    await page.goto(`/${oda}/`);
    const abas = page.getByRole('tab');
    await expect(abas).toHaveCount(4);
    for (let i = 0; i < 4; i += 1) await abas.nth(i).click();
    await expect(page.locator('.bloco-erro')).toHaveCount(0);
    expect(erros).toEqual([]);
  });

  test(`${oda}: sem rolagem horizontal em 360 px`, async ({ page }) => {
    await page.setViewportSize({ width: 360, height: 800 });
    for (const aba of ABAS) {
      await page.goto(`/${oda}/#${aba}`);
      await expect(page.getByRole('tab')).toHaveCount(4);
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(360);
    }
  });
}

test('oda-01: o terminal simulado reproduz o 409 da agenda', async ({ page }) => {
  await page.goto('/oda-01/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  const campo = painel.getByLabel('Digite um comando').first();
  await campo.fill('python3 main.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').first()).toContainText('HTTP 409 CONFLICT');
});

test('oda-03: o terminal simulado reproduz o NOT_FOUND do gRPC', async ({ page }) => {
  await page.goto('/oda-03/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  const campo = painel.getByLabel('Digite um comando').nth(1);
  await campo.fill('python demo.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').nth(1)).toContainText('NOT_FOUND');
});

const DIAGRAMAS_CONCEITOS = { 'oda-03': 1, 'oda-04': 1, 'oda-05': 1, 'oda-06': 1, 'oda-07': 1, 'oda-08': 2, 'oda-09': 3, 'oda-10': 1, 'oda-11': 2, 'oda-12': 4, 'oda-13': 3 };

for (const [oda, quantidade] of Object.entries(DIAGRAMAS_CONCEITOS)) {
  test(`${oda}: os diagramas da aba Conceitos viram SVG`, async ({ page }) => {
    await page.goto(`/${oda}/#conceitos`);
    const painel = page.locator('#painel-conceitos');
    await expect(painel.locator('.diagrama__area > svg, .diagrama__area > img')).toHaveCount(quantidade, { timeout: 15000 });
    await expect(painel.locator('.bloco-erro')).toHaveCount(0);
  });
}

test('oda-05: o terminal simulado reproduz o 503 da falha parcial', async ({ page }) => {
  await page.goto('/oda-05/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  const campo = painel.getByLabel('Digite um comando').first();
  await campo.fill('python demo_falha_parcial.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').first()).toContainText('dependencia_indisponivel');
});

test('oda-06: o terminal simulado reproduz a compensação da SAGA', async ({ page }) => {
  await page.goto('/oda-06/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  const campo = painel.getByLabel('Digite um comando').first();
  await campo.fill('python demo.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').first()).toContainText('requer_intervencao');
});

test('oda-07: o terminal simulado reproduz a recusa 401 por credencial ausente', async ({ page }) => {
  await page.goto('/oda-07/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  const campo = painel.getByLabel('Digite um comando').first();
  await campo.fill('python demo_autenticacao.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').first()).toContainText('401 credencial_ausente');
});

test('oda-08: o terminal emulado mostra o aviso de saída emulada e a verificação da borda', async ({ page }) => {
  await page.goto('/oda-08/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  await expect(painel.locator('.faixa--captura').first()).toContainText('Saída emulada. Com Docker instalado');
  const campo = painel.getByLabel('Digite um comando').nth(2);
  await campo.fill('python verificar_borda.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').nth(2)).toContainText('[1] Sem chave');
});

test('oda-09: o terminal simulado reproduz a cobrança única do consumidor idempotente', async ({ page }) => {
  await page.goto('/oda-09/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  const campo = painel.getByLabel('Digite um comando').nth(2);
  await campo.fill('python demo_reentrega.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').nth(2)).toContainText('duplicata reconhecida, nenhuma cobrança nova');
});

test('oda-09: o alô mundo publica um evento e Faturamento confirma a leitura', async ({ page }) => {
  await page.goto('/oda-09/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  const campo = painel.getByLabel('Digite um comando').nth(0);
  await campo.fill('python alo_mundo.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').nth(0)).toContainText('confirma a leitura do offset 0 (commit)');
});

test('oda-10: o terminal emulado mostra o aviso de saída emulada e a reentrega no Kafka', async ({ page }) => {
  await page.goto('/oda-10/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  await expect(painel.locator('.faixa--captura').first()).toContainText('Saída emulada. Com Docker instalado');
  const campo = painel.getByLabel('Digite um comando').nth(2);
  await campo.fill('docker compose run --rm cliente');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').nth(2)).toContainText('[5] Falha antes do commit e reentrega');
});

test('oda-11: o terminal simulado reproduz a escrita condicional da réplica B', async ({ page }) => {
  await page.goto('/oda-11/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  const campo = painel.getByLabel('Digite um comando').nth(1);
  await campo.fill('python demo_estado_externo.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').nth(1)).toContainText('nenhum protocolo novo');
});

test('oda-12: o terminal simulado reproduz o desvio de evt-202 para a DLQ', async ({ page }) => {
  await page.goto('/oda-12/#laboratorio');
  const painel = page.locator('#painel-laboratorio');
  const campo = painel.getByLabel('Digite um comando').nth(2);
  await campo.fill('python demo_dlq.py');
  await campo.press('Enter');
  await expect(painel.locator('.terminal__tela').nth(2)).toContainText('na DLQ: 1');
});

test('oda-11: a topologia em SVG carrega e oferece a leitura textual', async ({ page }) => {
  await page.goto('/oda-11/#conceitos');
  const painel = page.locator('#painel-conceitos');
  const figura = painel.locator('img.diagrama__figura').first();
  await expect(figura).toBeVisible();
  expect(await figura.evaluate((img) => img.naturalWidth)).toBeGreaterThan(0);
  await painel.getByRole('button', { name: 'Leitura' }).first().click();
  await expect(painel.locator('.diagrama__leitura').first()).toContainText('nenhuma chamada sai da máquina');
});
