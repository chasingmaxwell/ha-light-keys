"""Light Keys: one tool that switches a single exposed light on or off."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Light Keys. The tool itself lives in llm.py."""
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload Light Keys. llm.py offers the tool only while an entry is loaded."""
    return True
