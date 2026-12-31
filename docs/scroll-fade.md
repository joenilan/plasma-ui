# Scroll fade

Draw the [area's](../plasma/scroll_area.blood) edge hints first in a stack, before its focus target and clipped content.

```blood
ScrollFade.edges(x,y,rtl).render(mut v,"fade",ui.Size { w,h },p)
```

Use measured horizontal and vertical ranges. Reserve `p.tokens.space.related` points on each edge, including when hints disappear. The decorative strokes sit in these gutters behind the viewport, so they take no input, cover no ring and add no Tab stop. Keys belong to the area. RTL swaps the horizontal edges.

Blood's built-in fade only handles the top edge and requires host support (`pkg/ui/slab/slab.blood:456–459`). These hints are three hairlines in `p.field_edge`, strongest beside the middle of the content they cut. They fade outward and toward both ends, so two edges do not meet in a corner. The content stays opaque. See [edge tests](../examples/gallery/scroll_fade_tests.blood). See the [shared window, speech and cost checks](example-checks.md).
