// EU JRC GHSL Settlement Model (GHS_SMOD V2-0, 2025): town / village class for each 1 km square over UP.
// Used by ookla_rural_urban.py to label speed tests as urban (21, 22, 23, 30) or rural (11, 12, 13).
var districts = ee.FeatureCollection('projects/YOUR_PROJECT/assets/up_districts_lgd');
var smod = ee.Image('JRC/GHSL/P2023A/GHS_SMOD_V2-0/2025').select('smod_code').toInt16();
Export.image.toDrive({
  image: smod, description: 'up_smod_2025', region: districts.geometry().bounds(),
  scale: 1000, crs: 'EPSG:4326', fileFormat: 'GeoTIFF', maxPixels: 1e9
});
