#include "TrayManager.h"
#include <QPainter>
#include <QMenu>
#include <QAction>

TrayManager::TrayManager(QObject* parent) : QObject(parent) {
    const QStringList symbols = {"M", "K", "H"};
    for (const auto& s : symbols) {
        auto* tray = new QSystemTrayIcon(this);
        tray->setIcon(makeIcon(s, "--", QColor("#FF6A1A")));
        auto* menu = new QMenu;
        QAction* open = menu->addAction("Открыть Shappy Monitor");
        QAction* quit = menu->addAction("Выход");
        connect(open, &QAction::triggered, this, &TrayManager::showWindowRequested);
        connect(quit, &QAction::triggered, this, &TrayManager::quitRequested);
        tray->setContextMenu(menu);
        tray->setToolTip("Shappy Monitor — заряд недоступен");
        connect(tray, &QSystemTrayIcon::activated, this, [this](QSystemTrayIcon::ActivationReason r) {
            if (r == QSystemTrayIcon::Trigger || r == QSystemTrayIcon::DoubleClick) emit showWindowRequested();
        });
        icons_.append(tray);
    }
}
QIcon TrayManager::makeIcon(const QString& symbol, const QString& value, const QColor& color) const {
    QPixmap pix(64,64); pix.fill(Qt::transparent);
    QPainter p(&pix); p.setRenderHint(QPainter::Antialiasing);
    p.setBrush(QColor("#171719")); p.setPen(QPen(QColor(255,255,255,35),2)); p.drawRoundedRect(2,2,60,60,14,14);
    p.setPen(color); QFont f("Segoe UI", 17, QFont::Bold); p.setFont(f); p.drawText(QRect(4,4,56,34), Qt::AlignCenter, symbol);
    p.setPen(Qt::white); QFont small("Segoe UI", 10, QFont::DemiBold); p.setFont(small);
    p.drawText(QRect(2,35,60,23), Qt::AlignCenter, value);
    return QIcon(pix);
}
void TrayManager::updateBatteryLabels(const QString& mouse, const QString& keyboard, const QString& headphones) {
    const QStringList vals{mouse, keyboard, headphones};
    const QStringList names{"Мышь", "Клавиатура", "Наушники"};
    for (int i=0;i<icons_.size();++i) {
        icons_[i]->setIcon(makeIcon(QStringList{"M","K","H"}[i], vals[i], QColor("#FF6A1A")));
        icons_[i]->setToolTip(names[i] + ": " + (vals[i] == "--" ? "заряд недоступен" : vals[i]));
    }
}
void TrayManager::showAll() { for (auto* i : icons_) i->show(); }
