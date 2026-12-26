#include "monitor.hpp"
#include <dwmapi.h>
#include <QtWidgets>
#include <array>
#include <atomic>
#include <condition_variable>
#include <mutex>
#include <thread>

static QColor accent("#FF5500");

class Card : public QWidget {
    QString title, big = "—", detail;
    double value = 0;
    QList<double> history;
    bool graph;
    QVariantAnimation anim;
public:
    Card(QString t, bool g) : title(t), graph(g) {
        setMinimumSize(230, g ? 210 : 150);
        anim.setDuration(200);
        QObject::connect(&anim, &QVariantAnimation::valueChanged, this,
                         [this](const QVariant& v) { value = v.toDouble(); update(); });
    }
    void set(double pct, const QString& text) {
        big = pct < 0 ? "Недоступно" : QString::number(qRound(pct)) + "%";
        detail = text;
        anim.stop(); anim.setStartValue(value); anim.setEndValue(qMax(0.0, pct)); anim.start();
        if (graph && pct >= 0) { history << pct; if (history.size() > 60) history.removeFirst(); }
        update();
    }
    void paintEvent(QPaintEvent*) override {
        QPainter p(this);
        p.setRenderHint(QPainter::Antialiasing);
        QRectF r = QRectF(rect()).adjusted(1, 1, -1, -1);
        p.setBrush(QColor("#141416"));
        p.setPen(underMouse() ? QPen(accent, 1.5) : QPen(QColor(255, 255, 255, 20)));
        p.drawRoundedRect(r, 24, 24);
        QFont f("Inter"); f.setPixelSize(13); p.setFont(f);
        p.setPen(QColor("#8E8E93"));
        p.drawText(QRectF(20, 14, width() - 40, 20), Qt::AlignLeft, p.fontMetrics().elidedText(title, Qt::ElideRight, width() - 40));
        p.drawText(QRectF(20, 78, width() - 40, 40), Qt::AlignLeft | Qt::TextWordWrap, detail);
        QFont n("Consolas"); n.setPixelSize(big.size() > 5 ? 22 : 34); n.setBold(true); p.setFont(n);
        p.setPen(Qt::white);
        p.drawText(QRectF(20, 34, width() - 40, 42), Qt::AlignVCenter, big);
        QRectF bar(20, 124, width() - 40, 6);
        p.setPen(Qt::NoPen);
        p.setBrush(QColor(255, 255, 255, 20)); p.drawRoundedRect(bar, 3, 3);
        bar.setWidth(bar.width() * value / 100);
        p.setBrush(accent); p.drawRoundedRect(bar, 3, 3);
        if (graph && history.size() > 1) {
            QPainterPath path;
            double step = (width() - 40) / 59.0;
            for (int i = 0; i < history.size(); ++i) {
                QPointF pt(20 + (60 - history.size() + i) * step, height() - 16 - history[i] * (height() - 158) / 100);
                i ? path.lineTo(pt) : path.moveTo(pt);
            }
            p.setBrush(Qt::NoBrush); p.setPen(QPen(accent, 1.5)); p.drawPath(path);
        }
    }
    bool event(QEvent* e) override {
        if (e->type() == QEvent::Enter || e->type() == QEvent::Leave) update();
        return QWidget::event(e);
    }
};

static QIcon trayIcon(int kind, int level) {
    QPixmap px(64, 64); px.fill(Qt::transparent);
    QPainter p(&px);
    p.setRenderHint(QPainter::Antialiasing);
    p.setPen(QPen(accent, 4));
    if (kind == 0) { p.drawRoundedRect(23, 2, 18, 24, 9, 9); p.drawLine(32, 4, 32, 11); }
    else if (kind == 1) { p.drawRoundedRect(8, 5, 48, 20, 4, 4); p.drawLine(20, 18, 44, 18); }
    else { p.drawArc(14, 3, 36, 36, 0, 180 * 16); p.drawRect(14, 18, 7, 9); p.drawRect(43, 18, 7, 9); }
    QFont f("Segoe UI"); f.setPixelSize(level == 100 ? 30 : 38); f.setBold(true); p.setFont(f);
    p.setPen(Qt::white);
    p.drawText(QRect(0, 26, 64, 40), Qt::AlignCenter, level < 0 ? "—" : QString::number(level));
    return QIcon(px);
}

class Window : public QWidget {
    static constexpr const char* kRun = "HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run";
    const std::array<QString,3> names{"Мышь", "Клавиатура", "Наушники"};
    const std::array<QStringList,3> words{{{"mouse", "мыш", "mx master"}, {"keyboard", "keys", "клав"},
                                           {"head", "buds", "airpods", "wh-", "wf-", "науш"}}};
    QSettings cfg{"Shappy", "Monitor"};
    std::array<Card*,5> sys{};
    std::array<Card*,3> dev{};
    std::array<QSystemTrayIcon*,3> tray{};
    std::array<QString,3> seen;
    QList<Device> devices;
    QMenu menu;

    void buildMenu(std::atomic<int>& interval) {
        menu.addAction("Открыть Shappy Monitor", this, [this] { showNormal(); activateWindow(); });
        for (int i = 0; i < 3; ++i) {
            QMenu* sub = menu.addMenu(names[i]);
            QObject::connect(sub, &QMenu::aboutToShow, this, [this, sub, i] {
                sub->clear();
                QString key = QString("device%1").arg(i);
                sub->addAction("Определять автоматически", this, [this, key] { cfg.remove(key); });
                for (const Device& d : devices)
                    sub->addAction(d.name, this, [this, key, n = d.name] { cfg.setValue(key, n); });
                QAction* a = sub->addAction("Показывать значок в трее");
                a->setCheckable(true);
                a->setChecked(cfg.value(QString("show%1").arg(i), true).toBool());
                QObject::connect(a, &QAction::toggled, this, [this, i](bool on) {
                    cfg.setValue(QString("show%1").arg(i), on);
                    tray[i]->setVisible(on || i == 0);  // один значок остаётся для меню
                });
            });
        }
        QMenu* rate = menu.addMenu("Интервал обновления");
        for (int sec : {1, 2, 5})
            rate->addAction(QString("%1 с").arg(sec), this, [this, sec, &interval] { interval = sec; cfg.setValue("interval", sec); });
        menu.addAction("Цвет акцента…", this, [this] {
            QColor c = QColorDialog::getColor(accent, this);
            if (c.isValid()) { accent = c; cfg.setValue("accent", c.name()); update(); }
        });
        QAction* run = menu.addAction("Запускать вместе с Windows");
        run->setCheckable(true);
        run->setChecked(QSettings(kRun, QSettings::NativeFormat).contains("ShappyMonitor"));
        QObject::connect(run, &QAction::toggled, this, [](bool on) {
            QSettings r(kRun, QSettings::NativeFormat);
            if (on) r.setValue("ShappyMonitor", "\"" + QDir::toNativeSeparators(qApp->applicationFilePath()) + "\" --tray");
            else r.remove("ShappyMonitor");
        });
        menu.addSeparator();
        menu.addAction("Выход", qApp, &QApplication::quit);
    }
public:
    explicit Window(std::atomic<int>& interval) {
        accent = QColor(cfg.value("accent", "#FF5500").toString());
        interval = cfg.value("interval", 1).toInt();
        setWindowTitle("Shappy Monitor");
        setStyleSheet("QWidget{background:#09090B;color:#fff;font-family:Inter,'Segoe UI'}"
                      "QMenu{background:#141416;border:1px solid #2a2a2d;padding:6px}"
                      "QMenu::item{padding:7px 24px;border-radius:8px}QMenu::item:selected{background:#2a2a2d}"
                      "QPushButton{background:#141416;border-radius:16px;padding:8px 18px}QPushButton:pressed{background:#2a2a2d}");
        buildMenu(interval);
        auto* root = new QVBoxLayout(this);
        root->setContentsMargins(24, 20, 24, 24); root->setSpacing(14);
        auto* head = new QHBoxLayout;
        auto* logo = new QLabel("Shappy Monitor"); logo->setStyleSheet("font-size:22px;font-weight:700");
        auto* settings = new QPushButton("Настройки");
        QObject::connect(settings, &QPushButton::clicked, this, [this, settings] {
            menu.popup(settings->mapToGlobal(QPoint(0, settings->height())));
        });
        head->addWidget(logo); head->addStretch(); head->addWidget(settings);
        root->addLayout(head);
        auto* grid = new QGridLayout; grid->setSpacing(14);
        const char* titles[]{"Процессор", "Видеокарта", "Память", "Диск C:", "Диск D:"};
        for (int i = 0; i < 5; ++i) grid->addWidget(sys[i] = new Card(titles[i], i < 3), i / 3, i % 3);
        root->addLayout(grid);
        auto* row = new QHBoxLayout; row->setSpacing(14);
        for (int i = 0; i < 3; ++i) {
            row->addWidget(dev[i] = new Card(names[i], false));
            tray[i] = new QSystemTrayIcon(trayIcon(i, -1), this);
            tray[i]->setContextMenu(&menu);
            QObject::connect(tray[i], &QSystemTrayIcon::activated, this, [this](auto reason) {
                if (reason == QSystemTrayIcon::Trigger) { showNormal(); activateWindow(); }
            });
            tray[i]->setVisible(cfg.value(QString("show%1").arg(i), true).toBool() || i == 0);
        }
        root->addLayout(row);
        BOOL dark = TRUE;
        DwmSetWindowAttribute(reinterpret_cast<HWND>(winId()), 20, &dark, sizeof(dark));
    }
    void apply(const Snapshot& s) {
        sys[0]->set(s.cpu, (s.ghz < 0 ? QString("Частота недоступна") : QString::number(s.ghz, 'f', 2) + " ГГц")
                    + QString(", потоков: %1\nТемпература: недоступно").arg(s.cores));
        sys[1]->set(s.gpu, s.gpuName + "\nVRAM: " + (s.vramText.isEmpty() ? "недоступно" : s.vramText));
        sys[2]->set(s.ram, s.ramText);
        sys[3]->set(s.c, s.cText);
        sys[4]->set(s.d, s.dText);
        devices = s.devices;
        for (int i = 0; i < 3; ++i) {
            QString chosen = cfg.value(QString("device%1").arg(i)).toString();
            Device found;
            for (const Device& d : devices) {
                bool match = d.name == chosen;
                if (chosen.isEmpty())
                    for (const QString& w : words[i]) match = match || d.name.contains(w, Qt::CaseInsensitive);
                if (match && (found.name.isEmpty() || d.connected)) found = d;
            }
            if (found.connected) seen[i] = QTime::currentTime().toString("HH:mm:ss");
            int level = found.connected ? found.battery : -1;
            QString name = !found.name.isEmpty() ? found.name : !chosen.isEmpty() ? chosen : names[i];
            QString status = found.connected ? "Подключено, обновлено " + seen[i] : "Не подключено или заряд не передаётся";
            dev[i]->set(level, name + "\n" + status);
            tray[i]->setIcon(trayIcon(i, level));
            tray[i]->setToolTip(name + "\nЗаряд: " + (level < 0 ? "Недоступно" : QString::number(level) + "%") + "\n" + status);
        }
    }
    void closeEvent(QCloseEvent* e) override { hide(); e->ignore(); }
};

int main(int argc, char** argv) {
    QApplication app(argc, argv);
    app.setQuitOnLastWindowClosed(false);
    QLockFile lock(QDir::temp().filePath("shappy-monitor.lock"));
    if (!lock.tryLock()) return 0;
    std::atomic<int> interval{1};
    Window window(interval);
    if (!app.arguments().contains("--tray")) window.show();
    // Все системные запросы идут в фоновом потоке; jthread сам останавливается при выходе.
    std::jthread worker([&](std::stop_token stop) {
        Sensors sensors;
        QList<Device> devices;
        std::mutex m; std::condition_variable_any cv;
        ULONGLONG nextScan = 0;
        while (!stop.stop_requested()) {
            Snapshot s = sensors.read();
            if (GetTickCount64() >= nextScan) { devices = readDevices(); nextScan = GetTickCount64() + 10000; }
            s.devices = devices;
            QMetaObject::invokeMethod(&window, [&window, s] { window.apply(s); }, Qt::QueuedConnection);
            std::unique_lock lk(m);
            cv.wait_for(lk, stop, std::chrono::seconds(interval.load()), [] { return false; });
        }
    });
    return app.exec();
}
