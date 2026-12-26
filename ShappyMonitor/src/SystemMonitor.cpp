#include "SystemMonitor.h"
#include <QStorageInfo>
#ifdef _WIN32
#include <windows.h>
#endif

SystemMonitor::SystemMonitor() = default;

SystemSnapshot SystemMonitor::sample() {
    SystemSnapshot s;
#ifdef _WIN32
    FILETIME idleFt{}, kernelFt{}, userFt{};
    if (GetSystemTimes(&idleFt, &kernelFt, &userFt)) {
        auto to64 = [](const FILETIME& t) -> unsigned long long {
            ULARGE_INTEGER u{}; u.LowPart = t.dwLowDateTime; u.HighPart = t.dwHighDateTime; return u.QuadPart;
        };
        const auto idle = to64(idleFt), kernel = to64(kernelFt), user = to64(userFt);
        if (hasPrevious_) {
            const auto idleDelta = idle - previousIdle_;
            const auto totalDelta = (kernel - previousKernel_) + (user - previousUser_);
            if (totalDelta > 0) {
                s.cpu.available = true;
                s.cpu.value = qBound(0.0, 100.0 * (1.0 - double(idleDelta) / double(totalDelta)), 100.0);
                s.cpu.detail = "Загрузка процессора";
            }
        }
        previousIdle_ = idle; previousKernel_ = kernel; previousUser_ = user; hasPrevious_ = true;
    }
    SYSTEM_INFO info{}; GetSystemInfo(&info);
    s.cpuDetail = QString("%1 логических ядер").arg(info.dwNumberOfProcessors);

    MEMORYSTATUSEX mem{}; mem.dwLength = sizeof(mem);
    if (GlobalMemoryStatusEx(&mem)) {
        s.ram.available = true;
        s.ram.value = double(mem.dwMemoryLoad);
        const double total = double(mem.ullTotalPhys) / (1024.0 * 1024.0 * 1024.0);
        const double free = double(mem.ullAvailPhys) / (1024.0 * 1024.0 * 1024.0);
        s.ram.detail = QString("%1 GB занято / %2 GB всего")
            .arg(total - free, 0, 'f', 1).arg(total, 0, 'f', 1);
    }
#endif
    auto readDisk = [](const QString& root) -> Metric {
        Metric m;
#ifdef _WIN32
        ULARGE_INTEGER freeBytes{}, totalBytes{}, totalFree{};
        const std::wstring path = root.toStdWString();
        if (GetDiskFreeSpaceExW(path.c_str(), &freeBytes, &totalBytes, &totalFree) && totalBytes.QuadPart > 0) {
            m.available = true;
            m.value = 100.0 * double(totalBytes.QuadPart - totalFree.QuadPart) / double(totalBytes.QuadPart);
            const double used = double(totalBytes.QuadPart - totalFree.QuadPart) / 1e9;
            const double total = double(totalBytes.QuadPart) / 1e9;
            m.detail = QString("%1 / %2 GB занято").arg(used, 0, 'f', 1).arg(total, 0, 'f', 1);
        }
#else
        Q_UNUSED(root);
#endif
        return m;
    };
    s.diskC = readDisk("C:\\");
    s.diskD = readDisk("D:\\");
    return s;
}
