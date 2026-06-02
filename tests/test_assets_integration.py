"""Tests for the asset register integration module."""

from midyear.integrations.assets import AssetRegister, fetch_asset_register

REQUIRED_ASSET_TYPES = {
    "public_equities",
    "real_estate",
    "fixed_income_credit",
    "cash_equivalents",
    "legacy",
}


def test_fetch_returns_asset_register() -> None:
    """fetch_asset_register returns an AssetRegister instance."""
    register = fetch_asset_register()
    assert isinstance(register, AssetRegister)


def test_asset_count_in_expected_range() -> None:
    """Total asset count is between 15 and 25."""
    register = fetch_asset_register()
    assert 15 <= len(register.assets) <= 25


def test_total_value_close_to_184m() -> None:
    """total_value_m is within £4M of the £184M target."""
    register = fetch_asset_register()
    assert 180.0 <= register.total_value_m <= 188.0


def test_required_asset_types_present() -> None:
    """All required asset types appear at least once in the register."""
    register = fetch_asset_register()
    present_types = {asset.asset_type for asset in register.assets}
    for required_type in REQUIRED_ASSET_TYPES:
        assert required_type in present_types, f"Required asset type '{required_type}' not found in register"


def test_all_assets_have_non_empty_name_id_and_type() -> None:
    """Every asset has a non-empty name, asset_id, and asset_type."""
    register = fetch_asset_register()
    for asset in register.assets:
        assert asset.name, f"Asset '{asset.asset_id}' has empty name"
        assert asset.asset_id, "Asset has empty asset_id"
        assert asset.asset_type, f"Asset '{asset.asset_id}' has empty asset_type"


def test_all_assets_have_positive_value() -> None:
    """Every asset has a non-null current_value_m greater than zero."""
    register = fetch_asset_register()
    for asset in register.assets:
        assert asset.current_value_m > 0, f"Asset '{asset.asset_id}' has non-positive value: {asset.current_value_m}"


def test_noise_fields_present_on_all_assets() -> None:
    """Every asset has non-empty custodian and acquisition_date fields."""
    register = fetch_asset_register()
    for asset in register.assets:
        assert asset.custodian, f"Asset '{asset.asset_id}' is missing custodian"
        assert asset.acquisition_date, f"Asset '{asset.asset_id}' is missing acquisition_date"
