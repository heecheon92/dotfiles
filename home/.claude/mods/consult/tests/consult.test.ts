import type { On } from 'claude-code'
import { expect, mock, test } from 'claude-code/testing'

// The engine stamps where a typed command came from; a test leaves it out.
const consult = ($: { command: { run: (input: never) => Promise<unknown> } }, args: string) =>
  $.command.run({ command: 'consult', args } as never)

const ENGINE_PROMPT = { sections: [{ id: 'intro', text: 'engine', scope: 'shared' as const }] }
const COMPOSE = {
  model: 'claude-opus-5-5',
  promptModel: 'claude-opus-5-5',
  surfaces: ['terminal' as const],
  tools: [],
  outputStyle: null,
  traits: [],
}
// What the engine itself would answer beneath the mod.
const engine = (on: On) => {
  mock.store(on)
  on('session.start', (_, e) => ({ cwd: e.cwd }) as never)
  on('ui.status', () => ({ value: undefined }) as never)
  on('command.register', (_, e) => ({ value: { command: e.name } }))
  on('prompt.compose', () => ENGINE_PROMPT)
}

test('/consult turns it on, the prompt says when to call it, and a call asks the chosen model', async ($, on) => {
  engine(on)
  const registered: string[] = []
  on('tool.register', (_, e) => {
    registered.push(e.name)
    return { value: { tool: `mcp__consult__${e.name}` } }
  })
  on('tool.list', () => ({ value: [] }))
  const asked: { model: string; system?: unknown; prompt: unknown; from?: unknown }[] = []
  on('model.complete', (_, e) => {
    asked.push(e as never)
    return {
      value: {
        isAnswered: true,
        text: 'Check the cache key first.',
        usage: { input_tokens: 10, output_tokens: 5 },
        model: 'fable',
      },
    } as never
  })

  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  expect((await $.prompt.compose(COMPOSE)).sections.map(s => s.id)).toEqual(['intro'])

  const on1 = await consult($, 'fable')
  expect(JSON.stringify(on1)).toContain('on with fable')
  expect(registered).toContain('ask')
  const ids = (await $.prompt.compose(COMPOSE)).sections.map(s => s.id)
  expect(ids).toEqual(['intro', 'consult:guide'])

  const ran = await $.tool.run({ tool: 'mcp__consult__ask', question: 'Is this right?' } as never)
  expect(JSON.stringify(ran)).toContain('Check the cache key first.')
  // A script's call reads `result`, which must be text, not an object.
  expect((ran as { result?: unknown }).result).toBe('Advice from fable:\n\nCheck the cache key first.')
  expect(asked[0]?.model).toBe('fable')
  expect(JSON.stringify(asked[0])).toContain('Is this right?')

  const off = await consult($, 'off')
  expect(JSON.stringify(off)).toContain('off.')
  expect((await $.prompt.compose(COMPOSE)).sections.map(s => s.id)).toEqual(['intro'])
})

test('an unknown model is refused and nothing changes', async ($, on) => {
  engine(on)
  const said = await consult($, 'gpt-9')
  expect(JSON.stringify(said)).toContain('Unknown model')
  expect((await $.prompt.compose(COMPOSE)).sections.map(s => s.id)).toEqual(['intro'])
})

test('a third call for one message is refused, and the next message resets the count', async ($, on) => {
  engine(on)
  on('tool.register', (_, e) => ({ value: { tool: `mcp__consult__${e.name}` } }))
  on('tool.list', () => ({ value: [] }))
  on('prompt.submit', (_, e) => ({ text: e.text }) as never)
  on('model.complete', () => ({
    value: { isAnswered: true, text: 'ok', usage: { input_tokens: 1, output_tokens: 1 }, model: 'fable' },
  }) as never)
  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  await consult($, 'fable')
  const ask = () => $.tool.run({ tool: 'mcp__consult__ask' } as never).then(r => JSON.stringify(r))

  await $.prompt.submit({ text: 'build it' } as never)
  expect(await ask()).toContain('ok')
  expect(await ask()).toContain('ok')
  expect(await ask()).toContain('already called 2 times')
  await $.prompt.submit({ text: 'next' } as never)
  expect(await ask()).toContain('ok')
})

test('an effort level goes with each call; without one, the session decides', async ($, on) => {
  engine(on)
  on('tool.register', (_, e) => ({ value: { tool: `mcp__consult__${e.name}` } }))
  on('tool.list', () => ({ value: [] }))
  const sent: unknown[] = []
  on('model.complete', (_, e) => {
    sent.push((e as { effort?: unknown }).effort)
    return {
      value: { isAnswered: true, text: 'ok', usage: { input_tokens: 1, output_tokens: 1 }, model: 'opus' },
    } as never
  })
  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })

  expect(JSON.stringify(await consult($, 'opus high'))).toContain('effort high')
  await $.tool.run({ tool: 'mcp__consult__ask' } as never)
  expect(JSON.stringify(await consult($, 'opus'))).toContain("the session's own")
  await $.tool.run({ tool: 'mcp__consult__ask' } as never)
  expect(sent).toEqual(['high', undefined])

  expect(JSON.stringify(await consult($, 'opus extreme'))).toContain('Unknown effort')
})

test('a failed call names the cause and says whether trying again can help', async ($, on) => {
  engine(on)
  on('tool.register', (_, e) => ({ value: { tool: `mcp__consult__${e.name}` } }))
  on('tool.list', () => ({ value: [] }))
  const usage = { input_tokens: 0, output_tokens: 0 }
  const failures = [
    { isAnswered: false, reason: 'api-error', status: 429, error: 'rate_limit', usage },
    { isAnswered: false, reason: 'api-error', status: 400, error: 'invalid_request', usage },
  ]
  on('model.complete', () => ({ value: failures.shift() }) as never)
  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  await consult($, 'fable')
  const ask = () => $.tool.run({ tool: 'mcp__consult__ask' } as never).then(r => JSON.stringify(r))

  const limited = await ask()
  expect(limited).toContain('rate_limit, HTTP status 429')
  expect(limited).toContain('try again later')
  const invalid = await ask()
  expect(invalid).toContain('invalid_request, HTTP status 400')
  expect(invalid).toContain('Carry on without it')
})
