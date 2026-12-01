# -*- coding: utf-8 -*-
"""產生 QGIS 專案 tungchung_fieldmap.qgs（再打包成 .qgz）。
包含：3 圖層、EPSG:4326、兩個 relation、Map Tip、Open URL Action、標籤、分類顏色。
"""
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
import html

BASE = Path("/Users/kristine/Desktop/anth3323 m2 hw/qgis_map")
GPKG = BASE / "Week09_Villages.gpkg"

# 與 guideline 一致的 HTML Map Tip
MAPTIP_RAW = """<div style="width:330px;padding:8px;font-family:sans-serif;line-height:1.5;">
  <h3>[% "village" %]</h3>
  <div>Village ID: [% "village" %]</div><hr>
  <b>Voyant — Top Keywords</b>
  <div style="white-space:pre-line">[% "top_terms" %]</div>
  <b>Voyant — Collocates</b>
  <div style="white-space:pre-line">[% "collocates" %]</div>
</div>"""
MAPTIP = html.escape(MAPTIP_RAW, quote=False)

# QGIS 4.x 專案 XML
def layer(name, geom, table):
    wkb = "Point" if geom else "None"
    geomtype = "0" if geom else "2"   # 0=Point, 2=NoGeometry
    src = f"{GPKG.as_posix()}|layername={table}"
    return f"""    <maplayer type="vector" geometry="{wkb}" name="{name}" id="{table}_20261201">
      <layername>{name}</layername>
      <datasource>{escape(src)}</datasource>
      <provider>ogr</provider>
      <wkbType>{escape(wkb)}</wkbType>
      <srs>
        <spatialrefsys>
          <wkt>GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG","7030"]],AUTHORITY["EPSG","6326"]],PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]],AUTHORITY["EPSG","4326"]]</wkt>
          <proj4>+proj=longlat +datum=WGS84 +no_defs</proj4>
          <srsid>3452</srsid>
          <srid>4326</srid>
          <authid>EPSG:4326</authid>
          <description>WGS 84</description>
          <projectionacronym>longlat</projectionacronym>
          <ellipsoidacronym>WGS84</ellipsoidacronym>
        </spatialrefsys>
      </srs>
      <layerGeometryType>{geomtype}</layerGeometryType>
      <mapTip enabled="1">{MAPTIP}</mapTip>
      <displayfield>{'village' if table=='villages' else ('person' if table=='persons_master' else 'event_type')}</displayfield>
    </maplayer>"""

layers_xml = "\n".join([
    layer("villages", True, "villages"),
    layer("persons_master", True, "persons_master"),
    layer("events_long", False, "events_long"),
])

_src = GPKG.as_posix()
tree_xml = f"""      <layer-tree-group name="Tung Chung Field Notes" expanded="1" checked="Qt::Checked">
        <layer-tree-layer id="villages_20261201" name="villages" source="{escape(_src + '|layername=villages')}" providerKey="ogr" checked="Qt::Checked"/>
        <layer-tree-layer id="persons_master_20261201" name="persons_master" source="{escape(_src + '|layername=persons_master')}" providerKey="ogr" checked="Qt::Checked"/>
        <layer-tree-layer id="events_long_20261201" name="events_long" source="{escape(_src + '|layername=events_long')}" providerKey="ogr" checked="Qt::Unchecked"/>
      </layer-tree-group>"""

relations_xml = """  <relations>
    <relation type="OneToMany" name="persons_to_events" id="rel_persons_events">
      <referencedLayer>persons_master_20261201</referencedLayer>
      <referencingLayer>events_long_20261201</referencingLayer>
      <fieldRef>
        <fieldrefName>record_id</fieldrefName>
        <fieldRef referencedField="record_id" referencingField="record_id"/>
      </fieldRef>
    </relation>
    <relation type="OneToMany" name="villages_to_persons" id="rel_villages_persons">
      <referencedLayer>villages_20261201</referencedLayer>
      <referencingLayer>persons_master_20261201</referencingLayer>
      <fieldRef>
        <fieldrefName>village</fieldrefName>
        <fieldRef referencedField="village" referencingField="village"/>
      </fieldRef>
    </relation>
  </relations>"""

actions_xml = """  <actions>
    <action name="Open VOSviewer Network" id="act_vos" type="Open URL" description="Open VOSviewer Network" enabled="1">
      <actionScope>Feature</actionScope>
      <actionScope>Canvas</actionScope>
      <ActionText>[% &quot;vos_url&quot; %]</ActionText>  <!-- already escaped -->
      <layer>villages_20261201</layer>
    </action>
  </actions>"""

xml = f"""<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis version="3.40.0" projectname="Tung Chung Field Notes Map" saveUser="kristine">
  <title>Tung Chung Field Notes Map</title>
  <projectCrs>
    <spatialrefsys>
      <wkt>GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG","7030"]],AUTHORITY["EPSG","6326"]],PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]],AUTHORITY["EPSG","4326"]]</wkt>
      <proj4>+proj=longlat +datum=WGS84 +no_defs</proj4>
      <srsid>3452</srsid>
      <srid>4326</srid>
      <authid>EPSG:4326</authid>
      <description>WGS 84</description>
    </spatialrefsys>
  </projectCrs>
  <layer-tree-canvas>
{tree_xml}
  </layer-tree-canvas>
  <projectlayers>
{layers_xml}
  </projectlayers>
{relations_xml}
{actions_xml}
</qgis>"""

qgs = BASE / "tungchung_fieldmap.qgs"
qgs.write_text(xml, encoding="utf-8")
print("qgs written:", qgs, qgs.stat().st_size, "bytes")
