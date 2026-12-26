#include "MainWindow.h"
#include "TrayManager.h"
#include "GraphWidget.h"
#include "DeviceWidget.h"
#include "SettingsWindow.h"
#include <QApplication>
#include <QCloseEvent>
#include <QStackedWidget>
#include <QVBoxLayout>
#include <QHBoxLayout>
#include <QGridLayout>
#include <QLabel>
#include <QPushButton>
#include <QFrame>
#include <QSettings>
#include <QStandardPaths>
#include <QDir>
#ifdef _WIN32
#include <windows.h>
#endif

static QString pct(const Metric& m) { return m.available ? QString::number(m.value, 'f', 0) + "%" : "N/A"; }
static QString detail(const Metric& m) { return m.available ? m.detail : "Данные недоступны"; }

MainWindow::MainWindow() {
    setWindowTitle("Shappy Monitor");
    setMinimumSize(980, 680); resize(1180, 780);
    tray_ = new TrayManager(this);
    connect(tray_, &TrayManager::showWindowRequested, this, [this]{ showNormal(); raise(); activateWindow(); });
    connect(tray_, &TrayManager::quitRequested, qApp, &QApplication::quit);
    buildUi();
    tray_->showAll();
    connect(&timer_, &QTimer::timeout, this, &MainWindow::refresh);
    timer_.start(1000);
    refresh();
}
QWidget* MainWindow::metricCard(const QString& title, QLabel*& value, QLabel*& info, GraphWidget* graph) {
    auto* card = new QWidget; card->setObjectName("card");
    auto* l = new QVBoxLayout(card); l->setContentsMargins(18,16,18,16); l->setSpacing(7);
    auto* t = new QLabel(title); t->setObjectName("cardTitle"); l->addWidget(t);
    value = new QLabel("—"); value->setObjectName("bigValue"); l->addWidget(value);
    info = new QLabel("Ожидание данных"); info->setObjectName("muted"); info->setWordWrap(true); l->addWidget(info);
    if (graph) l->addWidget(graph);
    return card;
}
QWidget* MainWindow::makeOverviewPage() {
    auto* page = new QWidget; auto* l = new QVBoxLayout(page); l->setContentsMargins(24,20,24,20);
    auto* heading = new QLabel("SYSTEM"); heading->setObjectName("sectionTitle"); l->addWidget(heading);
    auto* grid = new QGridLayout; grid->setSpacing(14);
    cpuGraph_ = new GraphWidget; ramGraph_ = new GraphWidget; gpuGraph_ = new GraphWidget;
    grid->addWidget(metricCard("CPU",cpuValue_,cpuDetail_,cpuGraph_),0,0);
    grid->addWidget(metricCard("GPU",gpuValue_,gpuDetail_,gpuGraph_),0,1);
    grid->addWidget(metricCard("RAM",ramValue_,ramDetail_,ramGraph_),0,2);
    grid->addWidget(metricCard("DISK C:",cValue_,cDetail_),1,0);
    grid->addWidget(metricCard("DISK D:",dValue_,dDetail_),1,1);
    auto* gpuName = new QLabel("GPU: —"); gpuName->setObjectName("muted"); gpuName_ = gpuName;
    l->addLayout(grid); l->addWidget(gpuName); l->addStretch();
    return page;
}
QWidget* MainWindow::makeDevicesPage() {
    auto* page = new QWidget; auto* l = new QVBoxLayout(page); l->setContentsMargins(24,20,24,20);
    auto* title = new QLabel("DEVICES"); title->setObjectName("sectionTitle"); l->addWidget(title);
    auto* grid = new QGridLayout; grid->setSpacing(14);
    mouse_ = new DeviceWidget("Mouse","⌁"); keyboard_ = new DeviceWidget("Keyboard","⌨"); headphones_ = new DeviceWidget("Headphones","♫");
    grid->addWidget(mouse_,0,0); grid->addWidget(keyboard_,0,1); grid->addWidget(headphones_,0,2);
    l->addLayout(grid); l->addStretch(); return page;
}
QWidget* MainWindow::makePerformancePage() {
    auto* page = new QWidget; auto* l = new QVBoxLayout(page); l->setContentsMargins(24,20,24,20);
    auto* t = new QLabel("PERFORMANCE"); t->setObjectName("sectionTitle"); l->addWidget(t);
    auto* note = new QLabel("История нагрузки обновляется каждую секунду. Данные GPU utilization и температуры не показываются без достоверного источника.");
    note->setObjectName("muted"); note->setWordWrap(true); l->addWidget(note);
    auto* c = new QWidget; c->setObjectName("card"); auto* cl = new QVBoxLayout(c);
    cl->addWidget(new QLabel("CPU load")); auto* cg = new GraphWidget; cl->addWidget(cg);
    connect(&timer_, &QTimer::timeout, this, [this,cg]{ Q_UNUSED(cg); });
    l->addWidget(c); l->addStretch(); return page;
}
QWidget* MainWindow::makeSettingsPage() {
    auto* w = new SettingsWindow;
    connect(w, &SettingsWindow::launchAtLoginChanged, this, &MainWindow::setLaunchAtLogin);
    connect(w, &SettingsWindow::minimizeToTrayChanged, this, [this](bool v){
        minimizeToTray_ = v; QSettings s("Shappy","ShappyMonitor"); s.setValue("minimizeToTray",v);
    });
    return w;
}
void MainWindow::buildUi() {
    auto* central = new QWidget; central->setObjectName("root"); setCentralWidget(central);
    auto* outer = new QHBoxLayout(central); outer->setContentsMargins(0,0,0,0); outer->setSpacing(0);
    auto* side = new QWidget; side->setObjectName("sidebar"); side->setFixedWidth(205);
    auto* sl = new QVBoxLayout(side); sl->setContentsMargins(16,24,16,20); sl->setSpacing(10);
    auto* brand = new QLabel("SHAPPY\nMONITOR"); brand->setObjectName("brand"); sl->addWidget(brand); sl->addSpacing(20);
    pages_ = new QStackedWidget;
    pages_->addWidget(makeOverviewPage()); pages_->addWidget(makeDevicesPage()); pages_->addWidget(makePerformancePage()); pages_->addWidget(makeSettingsPage());
    const QStringList names{"Overview","Devices","Performance","Settings"};
    for (int i=0;i<names.size();++i) {
        auto* b = new QPushButton(names[i]); b->setObjectName("navButton");
        connect(b,&QPushButton::clicked,this,[this,i]{pages_->setCurrentIndex(i);});
        sl->addWidget(b);
    }
    sl->addStretch();
    auto* footer = new QLabel("SHAPPY MONITOR  •  1.0"); footer->setObjectName("muted"); sl->addWidget(footer);
    auto* right = new QVBoxLayout; right->setContentsMargins(0,0,0,0); right->setSpacing(0);
    auto* top = new QWidget; top->setObjectName("topbar"); auto* tl = new QHBoxLayout(top); tl->setContentsMargins(24,12,24,12);
    auto* status = new QLabel("● SYSTEM ONLINE"); status->setObjectName("status"); tl->addWidget(status); tl->addStretch();
    auto* hide = new QPushButton("—"); hide->setObjectName("roundButton"); connect(hide,&QPushButton::clicked,this,&QWidget::showMinimized); tl->addWidget(hide);
    right->addWidget(top); right->addWidget(pages_);
    outer->addWidget(side); outer->addLayout(right,1);
    setStyleSheet(R"(
      QWidget#root { background:#09090B; color:#FFFFFF; font-family:"Segoe UI"; }
      QWidget#sidebar { background:#101012; border-right:1px solid rgba(255,255,255,18); }
      QWidget#topbar { background:#0D0D0F; border-bottom:1px solid rgba(255,255,255,18); }
      QLabel#brand { color:#FF6A1A; font-size:20px; font-weight:800; letter-spacing:2px; }
      QLabel#sectionTitle { color:#FF6A1A; font-size:12px; font-weight:800; letter-spacing:3px; padding-bottom:8px; }
      QLabel#cardTitle { color:#A1A1AA; font-size:13px; font-weight:600; }
      QLabel#bigValue { color:#FFFFFF; font-size:30px; font-weight:700; }
      QLabel#muted { color:#8E8E93; font-size:11px; }
      QLabel#deviceIcon { color:#FF6A1A; font-size:26px; min-width:34px; }
      QLabel#status { color:#FF6A1A; font-size:11px; font-weight:700; }
      QWidget#card { background:#141416; border:1px solid rgba(255,255,255,22); border-radius:18px; }
      QPushButton#navButton { text-align:left; color:#B8B8BE; background:transparent; border:0; border-radius:12px; padding:13px; font-size:13px; }
      QPushButton#navButton:hover { background:#242428; color:#FFFFFF; }
      QPushButton#roundButton { color:#FFFFFF; background:#222226; border:1px solid #35353A; border-radius:16px; min-width:34px; min-height:30px; }
      QPushButton#roundButton:hover { background:#FF6A1A; }
      QCheckBox { color:#E6E6E8; spacing:10px; padding:8px; }
      QCheckBox::indicator { width:18px; height:18px; }
    )");
}
void MainWindow::refresh() {
    const auto s = monitor_.sample();
    cpuValue_->setText(pct(s.cpu)); cpuDetail_->setText(s.cpu.available ? s.cpuDetail : "Сбор базовой статистики…");
    ramValue_->setText(pct(s.ram)); ramDetail_->setText(detail(s.ram));
    cValue_->setText(pct(s.diskC)); cDetail_->setText(detail(s.diskC));
    dValue_->setText(pct(s.diskD)); dDetail_->setText(detail(s.diskD));
    const Metric gu = gpu_.utilization();
    gpuValue_->setText(pct(gu)); gpuDetail_->setText(detail(gu)); gpuName_->setText("GPU: " + gpu_.adapterName() + " • " + (gpu_.memory().available ? gpu_.memory().detail : "VRAM: N/A"));
    cpuGraph_->addValue(s.cpu.available ? s.cpu.value : 0);
    ramGraph_->addValue(s.ram.available ? s.ram.value : 0);
    gpuGraph_->addValue(gu.available ? gu.value : 0);
    tray_->updateBatteryLabels("--","--","--");
    mouse_->setStatus("Заряд: N/A","Батарея мыши не доступна через универсальный интерфейс Windows");
    keyboard_->setStatus("Заряд: N/A","Батарея клавиатуры не доступна через универсальный интерфейс Windows");
    headphones_->setStatus("Заряд: N/A","Батарея наушников не доступна через универсальный интерфейс Windows");
}
void MainWindow::setLaunchAtLogin(bool enabled) {
    QSettings s("Shappy","ShappyMonitor"); s.setValue("launchAtLogin",enabled);
#ifdef _WIN32
    HKEY key{};
    if (RegOpenKeyExW(HKEY_CURRENT_USER, L"Software\\Microsoft\\Windows\\CurrentVersion\\Run", 0, KEY_SET_VALUE, &key) == ERROR_SUCCESS) {
        const QString path = QDir::toNativeSeparators(QCoreApplication::applicationFilePath());
        if (enabled) {
            const std::wstring value = (L"\"" + path.toStdWString() + L"\"");
            RegSetValueExW(key, L"ShappyMonitor", 0, REG_SZ, reinterpret_cast<const BYTE*>(value.c_str()), DWORD((value.size()+1)*sizeof(wchar_t)));
        } else RegDeleteValueW(key, L"ShappyMonitor");
        RegCloseKey(key);
    }
#endif
}
void MainWindow::closeEvent(QCloseEvent* event) {
    if (minimizeToTray_) { hide(); event->ignore(); }
    else event->accept();
}
