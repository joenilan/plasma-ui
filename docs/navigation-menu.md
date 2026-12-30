# Navigation Menu

A row or column of links, some of which open a panel. The [gallery demo](../examples/gallery/navigation.blood) uses it with a [Nav Stack](nav-stack.md).

```blood
let items = [plasma.NavigationItem { key: "home",label: "Library" },
    plasma.NavigationItem { key: "browse",label: "Browse",panel: true }]
menu.render(mut v,"menu","Music",items,group,current,first,layers,p,|e| send(.Menu(e)))
```

`current` is the ID of the current link. `first` is the first enabled control in the panel. Keep `NavigationMenu` and a [RootView](root.md) in state. `handle` returns a value only when a link is activated. Draw the panel last with `menu.popup(host).render`, and choose its position with [Placement](placement.md).

The list is one Tab stop. Arrows move through enabled items along `group.axis` and reverse in right-to-left layouts. Enter or Space opens a panel and leaves focus on its button. Tab then enters the panel. Escape or an outside press closes it and returns focus. Hover does not open panels.

The [narrow gallery layout](screenshots/navigation/dark-narrow-regular-panel.png) puts the panel below the whole list and reserves its height while open. This keeps the page actions clear of the panel. In a [wide window](screenshots/navigation/dark-wide-regular-panel.png) the panel opens beneath its own trigger, beside the page actions.

Call `group_entry` on the controls before and after the list, as the demo does, so Tab reaches the remembered item.

[Tests](../examples/gallery/navigation_menu_tests.blood) cover focus, placement, dismissal and idle redraws. See the [window, speech and cost checks](workspace-checks.md).
