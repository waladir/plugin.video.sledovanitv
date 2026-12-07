import os

import xbmcaddon
try:
    from xbmcvfs import translatePath
except ImportError:
    from xbmc import translatePath


def is_tfm():
    return xbmcaddon.Addon().getSetting('provider') == '1'


def account_key(name):
    return 'tfm_' + name if is_tfm() else name


def data_directory():
    path = translatePath(xbmcaddon.Addon().getAddonInfo('profile'))
    if is_tfm():
        path = os.path.join(path, 'tfm.sk')
    os.makedirs(path, exist_ok=True)
    return path
