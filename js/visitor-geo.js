/* Shared rules for "is this visitor somewhere we should open the map on?"
   Loaded as a classic script (window.SprayGeo). The IP check needs a US/CA
   region from /api/geo AND a point inside California. The Locate me button
   only has device coordinates, so it uses the same boundary.
   The boundary is the state line, not a rectangle: 120°W south to 39°N, then
   the straight line to the Colorado River at 35°N, then the river. A rectangle
   would treat Reno and Las Vegas as California. */
(function (root) {
  var SOUTH = 32.52;
  var NORTH = 42.02;
  var WEST = -124.55;
  var EAST_SOUTH = -114.45;
  var MERIDIAN = -120;
  var LINE_SOUTH_LAT = 35;
  var LINE_NORTH_LAT = 39;
  var LINE_EAST_AT_35 = -114.63;
  var SLACK = 0.02;

  function easternLimit(lat) {
    if (lat >= LINE_NORTH_LAT) return MERIDIAN;
    if (lat >= LINE_SOUTH_LAT) {
      var t = (LINE_NORTH_LAT - lat) / (LINE_NORTH_LAT - LINE_SOUTH_LAT);
      return MERIDIAN + (LINE_EAST_AT_35 - MERIDIAN) * t;
    }
    return EAST_SOUTH;
  }

  function inCaliforniaBounds(lat, lon) {
    lat = +lat;
    lon = +lon;
    if (!isFinite(lat) || !isFinite(lon)) return false;
    if (lat < SOUTH || lat > NORTH) return false;
    if (lon < WEST) return false;
    return lon <= easternLimit(lat) + SLACK;
  }

  function ipLooksLikeCalifornia(geo) {
    if (!geo || typeof geo !== 'object') return false;
    var country = String(geo.country == null ? '' : geo.country).trim().toUpperCase();
    var region = String(geo.region == null ? '' : geo.region).trim().toUpperCase();
    if (country !== 'US' || region !== 'CA') return false;
    return inCaliforniaBounds(geo.lat, geo.lon);
  }

  /* county / region / place / ll / embed, including values the page already
     folded in from a #hash. method, tab and donate are not a map view. */
  function explicitMapLink(link) {
    if (!link || typeof link !== 'object') return false;
    if (link.embed) return true;
    if (link.county) return true;
    if (link.region) return true;
    if (link.place) return true;
    if (link.layer === 'water-tests' || link.layer === 'planned-use' || link.layer === 'caltrans') return true;
    var view = link.view;
    if (view && isFinite(+view.lat) && isFinite(+view.lng)) return true;
    return false;
  }

  root.SprayGeo = {
    VISITOR_ZOOM: 11,
    GEO_TIMEOUT_MS: 2500,
    inCaliforniaBounds: inCaliforniaBounds,
    ipLooksLikeCalifornia: ipLooksLikeCalifornia,
    explicitMapLink: explicitMapLink
  };
})(typeof globalThis !== 'undefined' ? globalThis : this);
