// NASA Black Marble (VNP46A2): average night-time light per UP district, per quarter (2019 Q1 to 2026 Q2).
// Upload up_districts_lgd.zip (made by make_up_shapefile.py) as a table asset first, and change the path below.
var districts = ee.FeatureCollection('projects/YOUR_PROJECT/assets/up_districts_lgd');
var col = ee.ImageCollection('NASA/VIIRS/002/VNP46A2');
var quarters = [];
for (var y = 2019; y <= 2026; y++) {
  for (var q = 1; q <= 4; q++) {
    if (y === 2026 && q > 2) break;
    quarters.push([y, q]);
  }
}
var table = ee.FeatureCollection(quarters.map(function (yq) {
  var y = yq[0], q = yq[1];
  var start = ee.Date.fromYMD(y, (q - 1) * 3 + 1, 1);
  var end = start.advance(3, 'month');
  var nightly = col.filterDate(start, end).map(function (img) {
    return img.select('DNB_BRDF_Corrected_NTL')
              .updateMask(img.select('Mandatory_Quality_Flag').lte(1));   // keep good-quality nights only
  });
  var img = nightly.mean().rename('ntl').addBands(nightly.count().rename('good_nights'));
  var stats = img.reduceRegions({
    collection: districts,
    reducer: ee.Reducer.mean().combine({reducer2: ee.Reducer.sum(), sharedInputs: true}),
    scale: 463.3127165, tileScale: 4
  });
  return stats.map(function (f) {
    return f.set({year: y, quarter: q, nights_in_quarter: end.difference(start, 'day')}).setGeometry(null);
  });
})).flatten();
Export.table.toDrive({
  collection: table, description: 'up_ntl_district_quarter', fileFormat: 'CSV',
  selectors: ['district', 'lgd_code', 'year', 'quarter', 'ntl_mean', 'ntl_sum', 'good_nights_mean', 'nights_in_quarter']
});
