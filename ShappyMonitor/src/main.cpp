#include <QApplication>
#include <QFile>
#include <QStyleFactory>
#include "MainWindow.h"

int main(int argc, char *argv[]) {
    QApplication app(argc, argv);
    QApplication::setApplicationName("Shappy Monitor");
    QApplication::setOrganizationName("Shappy");
    QApplication::setQuitOnLastWindowClosed(false);
    if (QStyle* style = QStyleFactory::create("Fusion")) QApplication::setStyle(style);

    QFile styleFile(":/style.qss");
    Q_UNUSED(styleFile);
    MainWindow window;
    window.show();
    return app.exec();
}
