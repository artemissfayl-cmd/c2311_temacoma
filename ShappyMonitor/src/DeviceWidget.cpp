#include "DeviceWidget.h"
#include <QLabel>
#include <QVBoxLayout>
#include <QHBoxLayout>
DeviceWidget::DeviceWidget(const QString& title, const QString& symbol, QWidget* parent) : QWidget(parent) {
    setObjectName("card");
    auto* l = new QVBoxLayout(this); l->setContentsMargins(18,16,18,16); l->setSpacing(8);
    auto* top = new QHBoxLayout;
    auto* icon = new QLabel(symbol); icon->setObjectName("deviceIcon");
    auto* name = new QLabel(title); name->setObjectName("cardTitle");
    top->addWidget(icon); top->addWidget(name); top->addStretch(); l->addLayout(top);
    status_ = new QLabel("Заряд: недоступен"); status_->setObjectName("bigValue");
    detail_ = new QLabel("Windows не предоставил данные батареи"); detail_->setObjectName("muted");
    detail_->setWordWrap(true);
    l->addWidget(status_); l->addWidget(detail_);
}
void DeviceWidget::setStatus(const QString& status, const QString& detail) {
    status_->setText(status); detail_->setText(detail);
}
