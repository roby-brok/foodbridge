from django.test import override_settings


def before_all(context):
    # the switch is off on main until FB-11 and FB-12 are Done (FB-29)
    switch = override_settings(RESERVATIONS_ON=True)
    switch.enable()
    context.add_cleanup(switch.disable)
