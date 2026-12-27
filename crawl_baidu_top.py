import os
import re
import json
from datetime import datetime
from datetime import timezone
from datetime import timedelta
from collections import OrderedDict

import requests


def get_utc8now():
    utcnow = datetime.now(timezone.utc)
    utc8now = utcnow.astimezone(timezone(timedelta(hours=8)))
    return utc8now
    
    
def save_as_json(filename, records):
    dict_obj = {}
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            dict_obj = json.load(f, object_pairs_hook=OrderedDict)
    time_str = str(get_utc8now())
    for title, hot_index in records:
        time_count_dict = {'time': time_str, 'hot_index': hot_index}
        dict_obj.setdefault(title, []).append(time_count_dict)
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(dict_obj, f, indent=4, separators=(',',': '),
                  ensure_ascii=False, sort_keys=False)


def crawl_baidu_top(board='realtime'):
    response = requests.get(
        'https://top.baidu.com/board?tab={}'.format(board), timeout=30
    )
    response.raise_for_status()
    match = re.search(r'<!--s-data:(.*?)-->', response.text, re.S)
    if match is None:
        return [], []
    data = json.loads(match.group(1))
    titles, hot_indices = [], []
    for card in data.get('data', {}).get('cards', []):
        for item in card.get('content') or []:
            title = item.get('word')
            hot_index = item.get('hotScore')
            if title and hot_index:
                titles.append(title.strip())
                hot_indices.append(str(hot_index))
    return titles, hot_indices


if __name__ == '__main__':
    titles, hot_indices = crawl_baidu_top()
    records = list(zip(titles, hot_indices))
    if not records:
        raise SystemExit('No records crawled from top.baidu.com, aborting.')

    now = get_utc8now()
    year_str = now.strftime('%Y')
    date_str = now.strftime('%Y%m%d')
    os.makedirs(year_str, exist_ok=True)
    filename = os.path.join(year_str, '{} 百度实时热点.json'.format(date_str))
    save_as_json(filename, records)

    
