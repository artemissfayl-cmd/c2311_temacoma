#include "GraphWidget.h"
#include <QPainter>
#include <QPainterPath>
#include <QtMath>
GraphWidget::GraphWidget(QWidget* parent) : QWidget(parent) {
    setMinimumHeight(58); setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Fixed);
}
void GraphWidget::addValue(double value) {
    values_.append(qBound(0.0, value, 100.0));
    while (values_.size() > 60) values_.removeFirst();
    update();
}
void GraphWidget::paintEvent(QPaintEvent*) {
    QPainter p(this); p.setRenderHint(QPainter::Antialiasing);
    p.fillRect(rect(), Qt::transparent);
    const QRectF area = rect().adjusted(2, 5, -2, -5);
    for (int i=1;i<4;i++) {
        p.setPen(QPen(QColor(255,255,255,14), 1, Qt::DashLine));
        p.drawLine(QPointF(area.left(), area.top()+area.height()*i/4.0), QPointF(area.right(), area.top()+area.height()*i/4.0));
    }
    if (values_.size() < 2) return;
    QPainterPath path;
    for (int i=0;i<values_.size();++i) {
        const double x = area.left() + area.width()*i/(values_.size()-1);
        const double y = area.bottom() - area.height()*values_[i]/100.0;
        if (i==0) path.moveTo(x,y); else path.lineTo(x,y);
    }
    p.setPen(QPen(QColor("#FF6A1A"), 2.2, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
    p.drawPath(path);
}
