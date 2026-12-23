"""The Light Keys tools for the Assist API, which the MCP server serves.

Home Assistant marks HassTurnOn, HassTurnOff and HassLightSet as destructive,
because the first two also reach locks, covers and buttons. "Switch light"
reaches nothing but one exposed light, and a second call undoes the first, so
it is marked as a plain, repeatable change.

GetLiveContext is marked read-only, but keeps the default destructive mark, so
a cautious client can refuse to run it by itself. "Get lights" changes nothing
and says so in both marks.
"""

from typing import override

import probatio

from homeassistant.components.homeassistant import async_should_expose
from homeassistant.components.light import DOMAIN as LIGHT_DOMAIN
from homeassistant.components.llm import LLMTools
from homeassistant.const import (
    ATTR_ENTITY_ID,
    SERVICE_TURN_OFF,
    SERVICE_TURN_ON,
    STATE_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import intent
from homeassistant.helpers.llm import (
    LLM_API_ASSIST,
    LLMContext,
    Tool,
    ToolAnnotations,
    ToolInput,
    ToolResult,
)

from .const import DOMAIN


class SetLightTool(Tool):
    """Switch one exposed light on or off."""

    name = f"{DOMAIN}__set_light"
    title = "Switch light"
    description = (
        "Switches exactly one light on or off, by its name. "
        "It cannot control anything other than lights."
    )
    annotations = ToolAnnotations(destructive=False, idempotent=True, open_world=False)
    integration = DOMAIN
    parameters = probatio.Schema(
        {
            probatio.Required("name", description="The exact name of the light."): str,
            probatio.Required("on", description="true for on, false for off."): bool,
        }
    )

    @override
    async def async_call(
        self, hass: HomeAssistant, tool_input: ToolInput, llm_context: LLMContext
    ) -> ToolResult:
        """Switch the light."""
        args = self.parameters(tool_input.tool_args)
        match = intent.async_match_targets(
            hass,
            intent.MatchTargetsConstraints(
                name=args["name"],
                domains={LIGHT_DOMAIN},
                assistant=llm_context.assistant,
                single_target=True,
            ),
        )
        if not match.is_match or len(match.states) != 1:
            raise HomeAssistantError(f"No single exposed light named {args['name']}")
        state = match.states[0]
        if state.state == STATE_UNAVAILABLE:
            raise HomeAssistantError(f"{state.name} is unavailable")

        await hass.services.async_call(
            LIGHT_DOMAIN,
            SERVICE_TURN_ON if args["on"] else SERVICE_TURN_OFF,
            {ATTR_ENTITY_ID: state.entity_id},
            blocking=True,
            context=llm_context.context,
        )
        return ToolResult(data={"success": True, "name": state.name, "on": args["on"]})


class GetLightsTool(Tool):
    """Read which exposed lights are on."""

    name = f"{DOMAIN}__get_lights"
    title = "Get lights"
    description = (
        "Lists the lights and whether each one is on. It only reads. "
        "`on` is true for on, false for off, and null if the light does not answer."
    )
    annotations = ToolAnnotations(
        read_only=True, destructive=False, idempotent=True, open_world=False
    )
    integration = DOMAIN

    @override
    async def async_call(
        self, hass: HomeAssistant, tool_input: ToolInput, llm_context: LLMContext
    ) -> ToolResult:
        """List the lights."""
        self.parameters(tool_input.tool_args)
        assistant = llm_context.assistant
        if not assistant:
            raise HomeAssistantError("No assistant to list the exposed lights for")
        lights = [
            {
                "name": state.name,
                "on": {STATE_ON: True, STATE_OFF: False}.get(state.state),
            }
            for state in hass.states.async_all(LIGHT_DOMAIN)
            if async_should_expose(hass, assistant, state.entity_id)
        ]
        return ToolResult(
            data={"lights": sorted(lights, key=lambda light: light["name"])}
        )


@callback
def async_get_tools(
    hass: HomeAssistant, llm_context: LLMContext, api_id: str
) -> LLMTools | None:
    """Offer the tools in the Assist API."""
    if api_id != LLM_API_ASSIST or not llm_context.assistant:
        return None
    if not hass.config_entries.async_loaded_entries(DOMAIN):
        return None
    return LLMTools(tools=[SetLightTool(), GetLightsTool()])
