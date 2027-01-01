# Palettes

Order: values first, then hue, then saturation. Five base colours are enough, each with one or two tones for light and shadow. Give them unequal parts, near 60 / 25 / 10 / 5.
An identity in the project comes before this page.

| Way to build | Effect | Example: background, large, middle, dark, accent |
|---|---|---|
| **One hue**, five values | Calm, united | `#EEF3F1` `#BFD4CD` `#7FA99D` `#3E6B60` `#16302A` |
| **Neighbours + one opposite** | Alive, with a clear point | `#F4EBDD` `#E9A15B` `#C8553D` `#5A2A27` `#2F7F86` |
| **Two inks** and their mix | Printed, direct | `#F6F1E6` `#FF6B57` `#2B59C3` mix by `multiply` |
| **Neutrals + one accent** | Serious, precise | `#F2EFEA` `#CFC8BD` `#8A8378` `#2A2724` `#E4572E` |
| **Triangle**, one rules | Playful | `#FBF3DC` `#F2B632` `#D8433B` `#22315B` `#3C8D7A` |
| **Warm light, cold shadow** | Hour, depth | `#FFE3B3` `#F2A65A` `#B5655A` `#4B4E7A` `#1F2447` |
| **Night** | Mystery, glow | `#0E1424` `#1D2A44` `#3C5A7A` `#F3D9A4` `#FF8C61` |
| **Taken from a photo** | True to a place | Five values read in the photo of the user, then simplified |

## Rules

- In grey, two shapes that touch must stay separate. If not, change the value, not the hue.
- The strongest saturation goes where the eye must go, and only there.
- A shadow is not black with opacity: take the colour, darker, and turned to the cold or to the warm.
- Black and white are rarely pure: `#1A1A1A`, `#FBF8F2`.
- Meaning never comes from red and green alone.
- A colour has no universal meaning: ask or look at the culture of the public.
- Light and dark theme: same hues, values reversed for the background only. Look at both.

## Offer options

Give the same drawing in three palettes, with the CSS variables only. It costs few tokens, and the user sees instead of imagining.
