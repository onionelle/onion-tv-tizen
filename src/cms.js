(function (root) {
  'use strict';

  function isPayload(parsed) {
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed) || !Array.isArray(parsed.list)) return false;
    var sample = parsed.list[0];
    if (sample && (sample.vod_id != null || sample.vod_name)) return true;
    return Array.isArray(parsed.class) && parsed.code != null;
  }

  function baseUrl(value) {
    try {
      var url = new URL(value);
      return url.origin + url.pathname;
    } catch (error) {
      return String(value || '').split('?')[0];
    }
  }

  function withParams(api, params) {
    var url = new URL(baseUrl(api));
    Object.keys(params).forEach(function (key) {
      if (params[key] == null || params[key] === '') return;
      url.searchParams.set(key, String(params[key]));
    });
    return url.toString();
  }

  function listUrl(api, options) {
    var query = options || {};
    return withParams(api, {
      ac: query.ac || 'list',
      pg: query.pg || 1,
      pagesize: query.pagesize || '',
      t: query.t || '',
      wd: query.wd || '',
      sort_direction: query.sort_direction || ''
    });
  }

  function detailUrl(api, id) {
    return withParams(api, { ac: 'detail', ids: id });
  }

  function readScore(item) {
    var douban = parseFloat(item && item.vod_douban_score);
    var plain = parseFloat(item && item.vod_score);
    var score = douban > 0 ? douban : plain;
    if (!(score > 0) || score > 10) return '';
    return score.toFixed(1);
  }

  function parseList(parsed) {
    var list = parsed && Array.isArray(parsed.list) ? parsed.list : [];
    var classes = parsed && Array.isArray(parsed.class) ? parsed.class : [];
    return {
      page: Number(parsed && parsed.page) || 1,
      pageCount: Number(parsed && parsed.pagecount) || 1,
      total: Number(parsed && parsed.total) || list.length,
      classes: classes.map(function (item) {
        return {
          id: Number(item.type_id),
          parentId: Number(item.type_pid) || 0,
          name: String(item.type_name || '').trim()
        };
      }).filter(function (item) { return item.id && item.name; }),
      items: list.map(function (item) {
        var picture = String(item.vod_pic || '');
        return {
          id: item.vod_id,
          name: String(item.vod_name || '未命名').trim(),
          updatedAt: String(item.vod_time || item.vod_time_add || '').trim(),
          typeName: String(item.type_name || '').trim(),
          remarks: String(item.vod_remarks || '').trim(),
          year: String(item.vod_year || '').trim(),
          area: String(item.vod_area || '').trim(),
          score: readScore(item),
          pic: /^https?:\/\//i.test(picture) ? picture : ''
        };
      }).filter(function (item) { return item.id != null && item.name; })
    };
  }

  function stripHtml(value) {
    return String(value || '')
      .replace(/<[^>]+>/g, ' ')
      .replace(/&nbsp;/gi, ' ')
      .replace(/&amp;/gi, '&')
      .replace(/\s+/g, ' ')
      .trim();
  }

  function mediaScore(line) {
    return line.episodes.filter(function (episode) { return /\.m3u8(\?|$)/i.test(episode.url); }).length;
  }

  function parseLines(from, playUrl) {
    var names = String(from || '').split('$$$');
    var groups = String(playUrl || '').split('$$$');
    var lines = [];
    groups.forEach(function (group, index) {
      var episodes = [];
      group.split('#').forEach(function (part) {
        if (!part) return;
        var cut = part.indexOf('$');
        var name = cut === -1 ? '播放' : part.slice(0, cut);
        var media = cut === -1 ? part : part.slice(cut + 1);
        if (!/^https?:\/\//i.test(media)) return;
        episodes.push({ name: name || '播放', url: media });
      });
      if (!episodes.length) return;
      lines.push({ name: names[index] || ('线路 ' + (index + 1)), episodes: episodes });
    });
    lines.sort(function (left, right) { return mediaScore(right) - mediaScore(left); });
    return lines;
  }

  function parseDetail(parsed) {
    var item = parsed && parsed.list && parsed.list[0];
    if (!item) return null;
    var picture = String(item.vod_pic || '');
    return {
      id: item.vod_id,
      name: String(item.vod_name || '未命名').trim(),
      typeName: String(item.type_name || '').trim(),
      remarks: String(item.vod_remarks || '').trim(),
      year: String(item.vod_year || '').trim(),
      area: String(item.vod_area || '').trim(),
      score: readScore(item),
      actor: String(item.vod_actor || '').trim(),
      director: String(item.vod_director || '').trim(),
      content: stripHtml(item.vod_content || item.vod_blurb || '').slice(0, 180),
      pic: /^https?:\/\//i.test(picture) ? picture : '',
      lines: parseLines(item.vod_play_from, item.vod_play_url)
    };
  }

  root.MyTvCms = {
    isPayload: isPayload,
    baseUrl: baseUrl,
    listUrl: listUrl,
    detailUrl: detailUrl,
    parseList: parseList,
    parseDetail: parseDetail
  };
}(window));
