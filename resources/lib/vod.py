# -*- coding: utf-8 -*-
import sys
import xbmcgui
import xbmcplugin

from resources.lib.session import Session
from resources.lib.api import call_graphql
from resources.lib.epg import epg_listitem
from resources.lib.utils import get_url

def add_vod_item(_handle, node, label, series=False):
    """Přidá do výpisu položku VOD (film, epizodu nebo seriál)"""
    list_item = xbmcgui.ListItem(label=node['title'])
    item_data = {'title': node['title'], 'description': node.get('description', ''), 'year': '', 'poster': (node.get('poster') or {}).get('url', ''), 'backdrop': (node.get('backdrop') or {}).get('url', '')}
    list_item = epg_listitem(list_item=list_item, epg=item_data, icon=None)
    if series:
        url = get_url(action='list_series', id = node['id'], label=label + '/' + node['title'])
        xbmcplugin.addDirectoryItem(_handle, url, list_item, True)
    else:
        list_item.setContentLookup(False)
        list_item.setProperty('IsPlayable', 'true')
        url = get_url(action='play_vod_stream', id = node['id'])
        xbmcplugin.addDirectoryItem(_handle, url, list_item, False)

def list_categories(label):
    """Seznam kategorií"""
    _handle = int(sys.argv[1]) if len(sys.argv) > 1 else -1
    xbmcplugin.setPluginCategory(_handle, label)
    data = call_graphql(operationName='VodCategories', variables={}, PHPSESSID=Session().sessionid)
    for node in data.get('subItems', {}).get('nodes', {}):
        list_item = xbmcgui.ListItem(label=node['title'])
        url = get_url(action='list_category', id=node['id'], label=label + '/' + node['title'])
        xbmcplugin.addDirectoryItem(_handle, url, list_item, True)
    xbmcplugin.endOfDirectory(_handle, cacheToDisc=True)

def list_category(id, label):
    """Obsah kategorie"""
    _handle = int(sys.argv[1]) if len(sys.argv) > 1 else -1
    xbmcplugin.setPluginCategory(_handle, label)
    xbmcplugin.setContent(_handle, 'tvshows')
    variables = {'categoryId': id, 'offset': 0, 'limit': 200, 'posterSize': 512, 'backdropSize': 1280}
    data = call_graphql(operationName='Category', variables=variables, PHPSESSID=Session().sessionid)
    for node in data.get('subItems', {}).get('nodes', {}):
        if node['view'] == 'ITEM':
            add_vod_item(_handle, node, label)
        elif node['view'] == 'SERIES':
            add_vod_item(_handle, node, label, series=True)
    xbmcplugin.endOfDirectory(_handle, cacheToDisc=True)

def list_series(id, label):
    """Epizody seriálu"""
    _handle = int(sys.argv[1]) if len(sys.argv) > 1 else -1
    xbmcplugin.setPluginCategory(_handle, label)
    xbmcplugin.setContent(_handle, 'tvshows')
    variables = {'id': id, 'posterSize': 512, 'backdropSize': 1280}
    data = call_graphql(operationName='EpisodeItems', variables=variables, PHPSESSID=Session().sessionid)
    for serie in data.get('subItems', {}).get('nodes', {}):
        for node in serie.get('subItems', {}).get('nodes', {}):
            add_vod_item(_handle, node, label)
    xbmcplugin.endOfDirectory(_handle, cacheToDisc=True)
