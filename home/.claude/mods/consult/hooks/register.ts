import type { EngineInterface, ModelEffort, Register } from 'claude-code'

/**
 * consult: a second model the working model can ask for advice mid-task.
 *
 * /consult            shows whether it is on, and with which model
 * /consult <model> [effort]
 *                     turns it on with that model (fable, opus, sonnet, haiku
 *                     or a full claude-* id) and, optionally, an effort level
 *                     (low, medium, high, xhigh, max); without one, a call
 *                     runs at the session's own level. Remembered across
 *                     sessions
 * /consult off        turns it off
 *
 * While on, the model gets a tool, mcp__consult__ask. A call sends the
 * caller's whole conversation so far to the chosen model, with a reviewer's
 * brief, and returns its advice. A subagent that calls it sends its own
 * conversation. The system prompt says when to call it.
 */

const TOOL = 'ask'
const KEY = 'model'
const EFFORT_KEY = 'effort'
const EFFORTS: readonly ModelEffort[] = ['low', 'medium', 'high', 'xhigh', 'max']
const ALIASES = ['fable', 'opus', 'sonnet', 'haiku']
/** Calls allowed per message from the person: one to plan, one to check. */
const PER_TURN = 2

const BRIEF = [
  'You are a senior reviewer consulted by another model that is in the middle of a task.',
  'The conversation above is its work so far: the task, every tool call and result, and its reasoning.',
  'Read it, then answer its request below. Be direct and specific: name the approach you would take,',
  'the mistake or risk you see, or the check it should run, citing what in the conversation shows it.',
  'If its approach is sound, say so briefly. Do not repeat the conversation back. Keep it under 300 words.',
].join(' ')

const guide = (model: string) => `# Consulting a second model

You have a tool, \`mcp__consult__ask\`, backed by a second model (${model}). Calling it sends your whole conversation so far to that model, so it sees the task, every tool call and result, and your reasoning. You can add a focused \`question\`.

Most turns need no call. Do not call it for questions, conversation, explanations, small or mechanical edits, or a step whose next action a tool result already dictates.

Call it only on substantive work, at these moments:
- once before committing to an approach on a task of several steps, after orientation (finding files, reading sources);
- when stuck: an error that keeps coming back, an approach that is not converging, results that do not fit, or before changing approach;
- once when you believe a long task is done, after making the result durable (file written, change saved).

It answers at most ${PER_TURN} times per message from the person; spend them where a second opinion changes the outcome. Give the advice serious weight. If you follow it and it fails empirically, or you have primary-source evidence against a specific claim, adapt; when your evidence and the advice conflict, call it once more and name the conflict. Short reactive steps dictated by a tool result do not need a call.`

const isModel = (text: string) =>
  ALIASES.includes(text) || /^claude-[a-z0-9.-]+$/.test(text)

const chosen = async ($: EngineInterface) => {
  const value = await $.store.get(KEY)
  return typeof value === 'string' ? value : undefined
}

/** The effort a call asks for; undefined: the session's own level. */
const chosenEffort = async ($: EngineInterface) => {
  const value = await $.store.get(EFFORT_KEY)
  return EFFORTS.find(level => level === value)
}

const label = (model: string, effort: ModelEffort | undefined) =>
  effort ? `${model} · ${effort}` : model

const offer = async ($: EngineInterface, model: string | undefined) => {
  $.ui.status(model ? label(model, await chosenEffort($)) : undefined)
  if (!model) {
    const listed = await $.tool.list()
    if (listed.some(tool => tool.name === `mcp__${$.plugin.name}__${TOOL}`)) {
      await $.tool.register({ name: TOOL, description: 'Off.' }).then(t => t.dispose())
    }
    return
  }
  await $.tool.register({
    name: TOOL,
    title: 'Consult',
    description: `Ask a second model (${model}) for advice. It reads your whole conversation so far, so give only a short, focused question; leave it out for a general review of where you are.`,
    inputSchema: {
      type: 'object',
      properties: {
        question: {
          type: 'string',
          description: 'What you want advice on, in a sentence or two (optional).',
        },
      },
    },
    isDeferred: false,
    isReadOnly: true,
    whenToUse: 'Before committing to an approach, when stuck, or before declaring a long task done.',
  })
}

export const register: Register = on => {
  let used = 0

  on('prompt.submit', ($, e, next) => {
    used = 0
    return next(e)
  })

  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'consult',
      description: 'Let the model consult a second model: /consult <model> [effort] | off',
      argumentHint: '[fable|opus|sonnet|haiku|off] [low|medium|high|xhigh|max]',
    })
    await offer($, await chosen($))
    return next(e)
  })

  on('command.run', { command: 'consult' }, async ($, e) => {
    const [arg = '', level, ...rest] = e.args.trim().toLowerCase().split(/\s+/)
    if (arg === '') {
      const model = await chosen($)
      const effort = await chosenEffort($)
      return {
        text: model
          ? `on with ${model}, effort ${effort ?? "the session's own"}. /consult off turns it off; /consult <model> [effort] switches.`
          : 'off. /consult fable (or opus, sonnet, haiku), optionally with an effort level, turns it on.',
      }
    }
    if (arg === 'off') {
      await $.store.delete(KEY)
      await $.store.delete(EFFORT_KEY)
      await offer($, undefined)
      return { text: 'off.' }
    }
    if (!isModel(arg)) {
      return { text: `Unknown model "${arg}". Use fable, opus, sonnet, haiku, a claude-* id, or off.` }
    }
    const effort = EFFORTS.find(one => one === level)
    if ((level && !effort) || rest.length) {
      return { text: `Unknown effort "${[level, ...rest].join(' ')}". Use one of ${EFFORTS.join(', ')}, or leave it out for the session's own level.` }
    }
    await $.store.set(KEY, arg)
    if (effort) await $.store.set(EFFORT_KEY, effort)
    else await $.store.delete(EFFORT_KEY)
    await offer($, arg)
    return {
      text: `on with ${arg}, effort ${effort ?? "the session's own"}. The model can now call it when it needs advice.`,
    }
  })

  on('prompt.compose', async ($, e, next) => {
    const composed = await next(e)
    const model = await chosen($)
    if (!model) return composed
    return {
      sections: [
        ...composed.sections,
        { id: `${$.plugin.name}:guide`, text: guide(model), scope: 'session' },
      ],
    }
  })

  on('tool.run', { tool: 'mcp__consult__ask' }, async ($, e) => {
    const model = await chosen($)
    if (!model) return { deny: 'consult is off; /consult <model> turns it on.' }
    if (used >= PER_TURN) {
      return {
        deny: `consult already answered ${PER_TURN} times for this message; carry on with what it said, and call it again after the person's next message if needed.`,
      }
    }
    used += 1
    const question =
      typeof e.question === 'string' && e.question.trim()
        ? e.question.trim()
        : 'Review where I am: is my approach sound, what am I missing, and what should I do next?'
    const effort = await chosenEffort($)
    $.ui.status(`${label(model, effort)} · thinking`)
    const reply = await $.model.complete({
      model,
      ...(effort ? { effort } : {}),
      from: e.agentId ? { agentId: e.agentId } : {},
      system: BRIEF,
      prompt: `Request from the working model: ${question}`,
    })
    $.ui.status(label(model, effort))
    if (!reply.isAnswered) {
      return { deny: `consult got no answer from ${model} (${reply.reason}).` }
    }
    // The result is text: a call from a script reads `result` (only a direct
    // call reads `content`), and a script's tool result must be text.
    const advice = `Advice from ${model}:\n\n${reply.text}`
    return { result: advice, content: [{ type: 'text', text: advice }] }
  }).catch(($, e, next) =>
    next.called ? next(e) : { deny: 'consult failed before it could ask; carry on without it.' },
  )
}
