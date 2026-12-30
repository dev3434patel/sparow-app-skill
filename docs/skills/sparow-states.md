# States: `sparow-states`

Find the moments nobody drew, and break the screen on purpose.

![States: a question and the result](../images/sparow-states.png)

## Use it when

- The app works in the demo and breaks at the customer.
- Empty, loading, slow, offline, refused, sold out.
- Long names, 200% text, right-to-left, 300 items.
- The last check before the app store.

## Say this

> What did I forget on this screen?

> Write only the empty state for my search.

> Make test data that breaks this list.

## Have ready

The screen, and one normal answer of your server as JSON if you have it.

## You get

- A list of all states with the exact words for each.
- The states built, reachable one by one.
- Hard test data made from your own data.

## It will not

- Change your normal screen on the side.
- Write "Oops, something went wrong".

## The tool inside

[`states.py`](../../skills/sparow-states/scripts/states.py) names the states without an answer and turns one normal JSON file into long, empty, huge and right-to-left data. It also works alone:

```bash
python3 skills/sparow-states/scripts/states.py plan "Camera,Feed" --out states.json
```

[Download this skill](../../downloads/sparow-states.zip) · [Setup](../setup.md) · [All skills](../../README.md#the-skills)
