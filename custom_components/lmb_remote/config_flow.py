"""Choose the IR emitter that faces the lighting controller."""
import probatio

from homeassistant.components.infrared import async_get_emitters
from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig

from . import DOMAIN


class LmbRemoteConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return self._pick_emitter("user", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return self._pick_emitter("reconfigure", user_input)

    def _pick_emitter(self, step_id, user_input):
        emitters = async_get_emitters(self.hass)
        if not emitters:
            return self.async_abort(reason="no_emitters")

        errors = {}
        if user_input is not None:
            emitter = user_input["emitter"]
            if emitter in emitters:
                self._async_abort_entries_match({"emitter": emitter})
                data = {"emitter": emitter}
                if step_id == "reconfigure":
                    return self.async_update_reload_and_abort(self._get_reconfigure_entry(), data=data)
                return self.async_create_entry(title="Light My Bricks", data=data)
            errors["emitter"] = "invalid_emitter"

        schema = probatio.Schema({
            probatio.Required("emitter"): EntitySelector(
                EntitySelectorConfig(domain="infrared", include_entities=emitters)
            )
        })
        if step_id == "reconfigure":
            schema = self.add_suggested_values_to_schema(schema, self._get_reconfigure_entry().data)
        return self.async_show_form(step_id=step_id, data_schema=schema, errors=errors)
