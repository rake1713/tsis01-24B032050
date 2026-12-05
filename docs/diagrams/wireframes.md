# Low-fidelity wireframes (desktop and mobile)

Low-fidelity wireframes (first plan; the final look is the "Kinetic" redesign, decision D-05, but the page structure stayed the same):

Desktop (≥ 1100 px; from 900 px the hero is two columns but the menu stays behind the button)

```
+--------------------------------------------------------------------+
| R. Tanirbergen    Home Education Projects Activities Plans Contact |
|                                                  [ҚАЗ][РУС][ENG]   |
+--------------------------------------------------------------------+
|  +---------+   Ramazan Tanirbergen                                 |
|  |  photo  |   3rd year student, Information Systems, KBTU         |
|  |         |   Short introduction (2-3 sentences)                  |
|  +---------+   [Projects ->]  [Contact ->]                         |
|--------------------------------------------------------------------|
|  [ Education card ]  [ Projects card ]  [ Plans card ]             |
+--------------------------------------------------------------------+
| footer: (c) 2026 · Privacy statement · built with HTML/CSS/JS      |
+--------------------------------------------------------------------+
```

Mobile (360 px)

```
+------------------------+
| R. Tanirbergen    [≡]  |
| [ҚАЗ][РУС][ENG]        |
+------------------------+
|       +-------+        |
|       | photo |        |
|       +-------+        |
| Ramazan Tanirbergen    |
| 3rd year, IS, KBTU     |
| introduction text      |
| [Projects ->]          |
| [Contact ->]           |
|------------------------|
| [ Education card ]     |
| [ Projects card ]      |
| [ Plans card ]         |
+------------------------+
| footer                 |
+------------------------+
```

When [≡] is pressed the menu opens as a vertical list under the header (button has aria-expanded).

Inner pages use the same header and footer. Projects: grid of cards (3 columns desktop, 1 column mobile). Education: two blocks (university, school) and a list of subjects. Plans: vertical timeline.
