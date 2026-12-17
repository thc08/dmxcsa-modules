from Plugins.Plugin import PluginDescriptor

from . import _
from .monitor import DmxcsaMonitor, dmxcsaConfig


def main(session, **kwargs):
	session.open(DmxcsaMonitor)


def sessionstart(reason, **kwargs):
	dmxcsaConfig.setup()
	dmxcsaConfig.start()


def Plugins(**kwargs):
	return [
		PluginDescriptor(name=_("dmxcsa Monitor"), description=_("Live status of the dmxcsa module"), where=[PluginDescriptor.WHERE_PLUGINMENU, PluginDescriptor.WHERE_EXTENSIONSMENU], icon="plugin.png", fnc=main),
		PluginDescriptor(where=PluginDescriptor.WHERE_SESSIONSTART, fnc=sessionstart)
	]
