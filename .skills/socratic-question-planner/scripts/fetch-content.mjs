// fetch-content.mjs
'use strict';
import { lightpanda } from '@lightpanda/browser';
import puppeteer from 'puppeteer-core';

const URL_TO_FETCH = process.argv[2];
if (!URL_TO_FETCH) {
  console.error('Usage: node fetch-content.mjs <url>');
  process.exit(1);
}

const LP_HOST = '127.0.0.1';
const LP_PORT = 9222;

(async () => {
  let proc;
  try {
    proc = await lightpanda.serve({ host: LP_HOST, port: LP_PORT });
    const browser = await puppeteer.connect({ browserWSEndpoint: `ws://${LP_HOST}:${LP_PORT}` });

    const context = await browser.createBrowserContext();
    const page = await context.newPage();
    page.setDefaultTimeout(15000);

    await page.goto(URL_TO_FETCH, { waitUntil: 'domcontentloaded' });

    const content = await page.evaluate(() => {
      const title = document.title || '';
      const headings = Array.from(document.querySelectorAll('h1,h2,h3,h4'))
        .map(h => ({ level: parseInt(h.tagName[1]), text: h.textContent.trim() }));
      const paragraphs = Array.from(document.querySelectorAll('p'))
        .map(p => p.textContent.trim()).filter(t => t.length > 30);
      const lists = Array.from(document.querySelectorAll('ul,ol'))
        .map(l => Array.from(l.querySelectorAll('li')).map(li => li.textContent.trim()));
      const codeBlocks = Array.from(document.querySelectorAll('pre,code'))
        .map(c => c.textContent.trim()).filter(t => t.length > 20);
      return { title, headings, paragraphs, lists, codeBlocks };
    });

    console.log(JSON.stringify(content, null, 2));
    await page.close();
    await context.close();
    await browser.disconnect();
  } catch (error) {
    console.error(`Error: ${error.message}`);
    process.exit(1);
  } finally {
    if (proc) {
      proc.stdout.destroy();
      proc.stderr.destroy();
      proc.kill();
    }
  }
})();
