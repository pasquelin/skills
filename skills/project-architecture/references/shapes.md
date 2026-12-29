# Shapes

Take the smallest one that fits. All have the same law: **dependencies go in one direction, and a subject lives in one place**.

| Project | Shape |
|---|---|
| Under about 50 files | Flat, or by type. Do not divide more |
| Interface with several subjects | By feature |
| API or server | By domain, with layers inside |
| Several applications with common code | Packages in one repository |
| Library | One entry, the rest private |

## Interface, by feature

```
src/
  app/        start, routes, providers          can import: features, shared
  features/
    orders/   components, hooks, requests, types, index.ts     can import: shared
  shared/     ui, hooks, lib, api               can import: nothing above
```

- A file starts in its feature. It moves to `shared` when a **second** feature needs it, not before.
- A feature imports another one only by its `index.ts`. If two features always do it, they are one feature, or the common part goes to `shared`.
- The route or the page puts the features together. So they do not know each other.
- `index.ts` gives only what the outside uses. A file that exports all makes cycles and slow builds.
- If the framework owns a folder (`app/` of Next.js or Expo Router), its files stay thin and call the features.

The project already has `components`, `hooks`, `utils` by type? Keep them as `shared`, and move out only what one feature uses.

## Server, by domain

```
src/
  orders/     entry (route, resolver) -> service (rules) -> repository (data)
  shared/     errors, clock, database, messages
```

- The entry translates and verifies. The service decides. The repository reads and writes. Each one calls only the next.
- A domain calls the **service** of another domain, never its repository or its tables.
- By layers (`resolvers/`, `services/`, `repositories/`)? It is valid if each layer has a folder for each domain, with the same names.

## Several applications

```
apps/web  apps/admin  apps/mobile
packages/ui  packages/domain  packages/api-client
```

- First count the files that are really the same. Share those that must change **together**, not those that look similar.
- Start with one package without interface: types, formats, rules. Then the components.
- Separate repositories cost a publication for each change. If the same people change both sides, one repository costs less.
- An application never imports another one.

## Names

- A folder has the name of a subject of the trade, not of a technique: `billing`, not `managers`.
- Same place, same name: if `orders/api.ts` exists, `users/api.ts` has the same role.
- Tests live beside the file, or in the place that the project already uses.
- Three or four levels are sufficient.
