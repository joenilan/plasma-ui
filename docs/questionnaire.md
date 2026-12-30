# Questionnaire

The [workspace example](desktop-example.md#workspace-setup) checks every incoming answer against the current request ID and keeps a failed validation editable.

`Questionnaire` asks one question at a time, checks each answer and ends with a review. Open **Slider & Toggle → More → Questionnaire**, or read the [demo](../examples/gallery/questionnaire.blood).

```blood
let form = plasma.Questionnaire.new([
    plasma.Question { key: "format",prompt: "File format",kind: .Single,required: true,choices: [
        plasma.RadioItem { key: "wav",label: "WAV" },plasma.RadioItem { key: "mp3",label: "MP3" }] },
    plasma.Question { key: "notes",prompt: "Notes",kind: .Text }
])
```

A question is `.Single`, `.Multiple` or `.Text`. Keys and prompts must be unique. An invalid list gives an empty form that does nothing.

## Use it

Draw with `form.render(mut v,"questionnaire",width,p,send)` and pass its events to `form.handle(event,root,mut cmds)`, where `root` is the form's own ID.

- `handle` returns true once, when the answers are submitted. Read them with `form.answer(i)` or `form.selected(i,choice)`. Submit is gone by then, so move focus on. The demo focuses **Start again**.
- After each event, announce `form.status()`. It gives the question, the error or the step.
- Before the scene handles a key, call `form.composing_enter(scene,root,event)` and stop if it returns true. Enter then ends an input method's composition and leaves the question open.
- To restart, make a new `Questionnaire`.

## Moving through it

| Control | Result |
| --- | --- |
| Next, or Enter in a text answer | Check the answer. An error returns focus to the answer. |
| Previous | Go back and keep what was entered. |
| Skip | Leave an optional question empty. |
| Edit, on the review | Change one answer. Next returns to the review. |

## Limits

Questions follow a fixed order, without branching. Text answers take one line. Built-in wording is in English.

[Tests](../examples/gallery/questionnaire_tests.blood) · [Window, speech and cost checks](settings-checks.md)
