workspace.windowAdded.connect(function (w) {
    if (w.caption.indexOf("Window probe") !== 0) return
    function report() {
        const g = w.frameGeometry
        const c = w.clientGeometry
        print("PROBE", g.x, g.y, g.width, g.height, w.minimized, c.width, c.height)
    }
    w.frameGeometryChanged.connect(report)
    w.clientGeometryChanged.connect(report)
    w.minimizedChanged.connect(report)
    report()
})
