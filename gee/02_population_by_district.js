// EU JRC GHSL population (GHS_POP, P2023A): estimated population per UP district.
// Run once with years [2020, 2025] (export up_population_ghsl) and once with [2010, 2015]
// (export up_population_ghsl_2010_2015, used for the Census 2011 check).
var districts = ee.FeatureCollection('projects/YOUR_PROJECT/assets/up_districts_lgd');
var years = [2020, 2025];
var table = ee.FeatureCollection(years.map(function (y) {
  var pop = ee.Image('JRC/GHSL/P2023A/GHS_POP/' + y).select('population_count');
  return pop.reduceRegions({collection: districts, reducer: ee.Reducer.sum(), scale: 100, tileScale: 4})
            .map(function (f) { return f.set('year', y).setGeometry(null); });
})).flatten();
Export.table.toDrive({
  collection: table, description: 'up_population_ghsl', fileFormat: 'CSV',
  selectors: ['district', 'lgd_code', 'year', 'sum']
});
