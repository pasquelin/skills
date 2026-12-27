# Diagrams

Draw if the reader must understand an order, a choice, a link between parts, or a change of state. Do not draw a simple list.

| To show | Mermaid type |
|---|---|
| steps and choices | `flowchart` |
| who speaks to whom, in time | `sequenceDiagram` |
| life of an object | `stateDiagram-v2` |
| data and their links | `erDiagram` |
| dates | `timeline`, `gantt` |

GitHub and GitLab draw Mermaid in a `.md` file. It is text: it is easy to correct and to compare, and cheap for an agent. For
another tool, check first. For a screen, use a real image.

```mermaid
flowchart LR
    accTitle: Path of an order
    accDescr: The customer pays. If the payment is accepted, the order is prepared. If not, the customer tries again.
    A[Customer pays] --> B{Accepted?}
    B -- yes --> C[Order prepared]
    B -- no --> A
```

- One idea, 5 to 10 boxes, 15 at most. More: a general view, then one diagram for each part.
- Boxes have words of the reader, not names of classes. Arrows have a verb if their meaning is not evident.
- `accTitle` and `accDescr` speak to a person who does not see the image. Give the same information in the text near it.
- Set no colours by hand: they become impossible to read in the dark theme. Never put the meaning only in the colour.
- Put a text that contains `(`, `:` or `"` between double quotes. Do not name a box `end`.
- Look at the drawn result, also on a narrow screen: `flowchart TD` is easier to read on a phone than a long `LR`.
