#include "GpuMonitor.h"
#ifdef _WIN32
#include <windows.h>
#include <dxgi.h>
#endif

GpuMonitor::GpuMonitor() {
#ifdef _WIN32
    IDXGIFactory1* factory = nullptr;
    if (SUCCEEDED(CreateDXGIFactory1(__uuidof(IDXGIFactory1), reinterpret_cast<void**>(&factory)))) {
        IDXGIAdapter1* adapter = nullptr;
        if (factory->EnumAdapters1(0, &adapter) == S_OK) {
            DXGI_ADAPTER_DESC1 desc{};
            if (SUCCEEDED(adapter->GetDesc1(&desc))) {
                name_ = QString::fromWCharArray(desc.Description);
                memory_.available = true;
                memory_.value = double(desc.DedicatedVideoMemory) / (1024.0 * 1024.0 * 1024.0);
                memory_.detail = QString("%1 GB выделенной видеопамяти").arg(memory_.value, 0, 'f', 1);
            }
            adapter->Release();
        }
        factory->Release();
    }
#endif
    if (name_.isEmpty()) name_ = "Видеокарта не обнаружена";
}
Metric GpuMonitor::utilization() const { return {}; }
Metric GpuMonitor::memory() const { return memory_; }
QString GpuMonitor::adapterName() const { return name_; }
