/* Shared helpers for data/ingest_log.json.
   A missing state field means California. Multi-state loads use an array. */
(function (root) {
  function statesOf(load) {
    var raw = load && load.state;
    if (raw == null || raw === '') return ['CA'];
    if (Object.prototype.toString.call(raw) === '[object Array]') {
      return raw.map(function (s) { return String(s).toUpperCase(); }).filter(Boolean);
    }
    return [String(raw).toUpperCase()];
  }

  function isCaliforniaLoad(load) {
    var states = statesOf(load);
    if (!states.length) return true;
    for (var i = 0; i < states.length; i++) {
      if (states[i] !== 'CA') return false;
    }
    return true;
  }

  function isOutOfStateLoad(load) {
    return !isCaliforniaLoad(load);
  }

  function stagingIds(load) {
    var raw = load && load.staging_source_id;
    if (raw == null || raw === '') return [];
    var list = Object.prototype.toString.call(raw) === '[object Array]' ? raw : [raw];
    return list.map(function (n) { return Number(n); }).filter(function (n) { return n === n; });
  }

  function countsTowardApplications(load) {
    return !!(load && load.kind === 'applications');
  }

  function coversState(load, code) {
    var want = String(code || '').toUpperCase();
    return statesOf(load).indexOf(want) >= 0;
  }

  root.SprayIngestLog = {
    statesOf: statesOf,
    isCaliforniaLoad: isCaliforniaLoad,
    isOutOfStateLoad: isOutOfStateLoad,
    stagingIds: stagingIds,
    countsTowardApplications: countsTowardApplications,
    coversState: coversState
  };
})(typeof globalThis !== 'undefined' ? globalThis : this);
