#include "SettingsWindow.h"
#include <QVBoxLayout>
#include <QCheckBox>
#include <QLabel>
#include <QSettings>
SettingsWindow::SettingsWindow(QWidget* parent) : QWidget(parent) {
    setObjectName("page");
    auto* l = new QVBoxLayout(this); l->setContentsMargins(26,22,26,22); l->setSpacing(16);
    auto* title = new QLabel("Settings"); title->setObjectName("pageTitle"); l->addWidget(title);
    launch_ = new QCheckBox("Запускать вместе с Windows");
    minimize_ = new QCheckBox("Сворачивать в системный трей при закрытии");
    QSettings s("Shappy","ShappyMonitor");
    launch_->setChecked(s.value("launchAtLogin", false).toBool());
    minimize_->setChecked(s.value("minimizeToTray", true).toBool());
    l->addWidget(launch_); l->addWidget(minimize_);
    auto* note = new QLabel("Интервал обновления: 1 секунда. Заряд периферии зависит от поддержки конкретного устройства и Windows.");
    note->setObjectName("muted"); note->setWordWrap(true); l->addWidget(note); l->addStretch();
    connect(launch_, &QCheckBox::toggled, this, [this](bool v){ emit launchAtLoginChanged(v); });
    connect(minimize_, &QCheckBox::toggled, this, [this](bool v){ emit minimizeToTrayChanged(v); });
}
