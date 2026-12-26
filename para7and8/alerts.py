def format_drop(product):
    percent = product.price_drop(product.old_price)
    shown = f"{percent:.0f}" if percent >= 0.5 else "<1"
    return (f"{product.title}: {product.currency}{product.old_price:.2f} → "
            f"{product.currency}{product.price:.2f}, -{shown} %")


def print_alerts(drops):
    if not drops:
        print("Падіння цін не виявлено.")
        return
    print(f"Увага! Подешевшало товарів: {len(drops)}")
    for product in drops:
        print("  " + format_drop(product))
