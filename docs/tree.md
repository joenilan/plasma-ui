# Tree and File Tree

Use the working-tree [PathPicker](components/appearance.md#hierarchical-selection) for a single selection with lazy children, retries and a full display path.

A hierarchy with expansion, selection and one Tab stop. The [gallery demo](../examples/gallery/tree.blood) shows devices and project files.

```blood
let devices = plasma.Tree.new(true)
devices.refresh([
    plasma.TreeNode { key: "studio",label: "Studio",open: true },
    plasma.TreeNode { key: "mic",parent: "studio",label: "Microphone",icon: .Symbol(.Mic),trailing: "Live" }
])
devices.render(mut v,"devices",p,|move e| send(.Devices(move e)))
```

Pass the tree's width in points as the last argument to show as much of a long name as fits. Without it, a name stops at 23 characters, or 17 beside a trailing label. Readers always get the full name.

Keep the `Tree` in application state. Send events to `handle`, which returns `Activate(key)`, `Retry(key)` or `None`. `refresh` keeps expansion, selection and focus by key. Empty keys and later duplicates are ignored. Nodes with a missing parent or in a cycle are not shown. After editing `open` or `load` in place, call `flatten`.

- Up and Down move between visible rows. Right opens a branch or enters it. Left closes it or returns to its parent. Both reverse in right-to-left layouts.
- Home, End and typing a name move to a row. Enter activates it.
- `Tree.new(true)` allows several selections with Ctrl and Shift.
- Set `has_children` with `load: .Loading` or `.Failed` for children that arrive later. A failed branch shows a retry row.

## File Tree

`plasma.file_tree(paths,status)` turns slash-separated paths into nodes. Folders come first, and numbers sort by value, so `mix2` precedes `mix10`. A trailing slash marks a folder. The optional second list supplies each path's status text. It works on names only and never reads the disk.

## Limits

Every visible row is mounted. Use a [Virtual List](virtual-list.md) for very long flat collections. Blood 0.0.25 exposes set positions only on list items, so each row says its level and position in its text, in English.

[Tests](../examples/gallery/tree_tests.blood) cover ranges, refresh, file sorting, retry and flattening 10,000 nodes. See the [window, speech and cost checks](workspace-checks.md).
