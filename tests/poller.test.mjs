import assert from 'node:assert/strict';
import test from 'node:test';
import { classify, sonyOnly } from '../poller.mjs';

test('returns only whitelisted state and title fields', () => {
  assert.deepEqual(classify({basicPresence: {
    gameTitleInfoList:[{titleName:'Demo',launchPlatform:'PS5',npTitleId:'fake',icon:'ignore'}]
  }}), {state:'playing',title:'Demo'});
  assert.deepEqual(classify({basicPresence:{onlineStatus:'offline'}}), {state:'idle'});
  assert.deepEqual(classify({basicPresence:{gameTitleInfoList:[{titleName:'Demo',launchPlatform:'PS4'}]}}), {state:'idle'});
  assert.deepEqual(classify({basicPresence:{}}), {state:'unavailable'});
  assert.deepEqual(classify({error:{reason:'bad'}}), {state:'unavailable'});
  assert.deepEqual(classify({basicPresence:{gameTitleInfoList:[
    {titleName:'Demo',launchPlatform:'PS5'}, {titleName:'Other',launchPlatform:'PS5'}
  ]}}), {state:'unavailable'});
});

test('blocks private URLs, other accounts and redirects; permits own presence', async () => {
  let transmitted = 0;
  const wrapped = sonyOnly(async (url,opts) => {
    transmitted++;
    assert.equal(opts.redirect, 'error');
    return new Response('{"basicPresence":{"gameTitleInfoList":[]}}');
  });
  for (const path of [
    'http://127.0.0.1/',
    'https://m.np.playstation.com/api/userProfile/v1/internal/users/someone/basicPresences?type=primary',
    'https://m.np.playstation.com.evil.test/api/userProfile/v1/internal/users/me/basicPresences?type=primary',
    'https://m.np.playstation.com/api/userProfile/v1/internal/users/me/basicPresences?type=primary&other=1'
  ]) await assert.rejects(wrapped(path));
  const out = await wrapped('https://m.np.playstation.com/api/userProfile/v1/internal/users/me/basicPresences?type=primary');
  assert.deepEqual(await out.json(), {basicPresence:{gameTitleInfoList:[]}});
  assert.equal(transmitted, 1);
});
