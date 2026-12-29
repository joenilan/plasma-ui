// Qt supplies the Wayland data source, independently of Blood.
#include <QApplication>
#include <QDrag>
#include <QMimeData>
#include <QMouseEvent>
#include <QWidget>
#include <QTimer>

class Source : public QWidget {
    void mouseMoveEvent(QMouseEvent *e) override {
        if (!(e->buttons() & Qt::LeftButton)) return;
        QDrag drag(this);
        auto data = new QMimeData;
        data->setData("text/uri-list", "file:///tmp/one%20two.txt\r\n");
        drag.setMimeData(data);
        auto action = drag.exec(Qt::CopyAction);
        QTimer::singleShot(500, [action] { QApplication::exit(action == Qt::CopyAction ? 0 : 1); });
    }
};

int main(int argc, char **argv) {
    QApplication app(argc, argv);
    Source src;
    src.setWindowTitle("Drop source");
    src.resize(250,200);
    src.show();
    return app.exec();
}
