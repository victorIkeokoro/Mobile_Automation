import pytest


@pytest.mark.smoke
def test_requires_name_before_shopping(app):
    login = app.login()
    login.start_shopping(country="Bangladesh", name="", gender="Male")
    login.assert_toast_contains("Please enter your name")


@pytest.mark.smoke
def test_can_add_item_to_cart_and_see_total(app):
    login = app.login()
    login.start_shopping(country="Bangladesh", name="Victor", gender="Male")

    catalog = app.catalog()
    catalog.add_product_to_cart("Jordan 6 Rings")
    catalog.open_cart()

    cart = app.cart()
    cart.assert_contains_product("Jordan 6 Rings")
    cart.assert_total_matches_sum_of_items()
