# Nodes:
# id
# lat
# lon
# After: create blue call poles

# Edges:
# id
# <tag k="highway" v="
#   unclassified
#   residential
#   service
#   living_street
#   pedestrian
#   footway
#   cycleway
#   path
#   track
#   bridleway
#   steps
# "/>
# All the Nodes <nd ref=""/>

# Buildings
# id
# <tag k="building" v=""/>
# <tag k="name" v=""/>
# All the nodes <nd ref=""/>

import osmium as osm
import xml.etree.ElementTree as ET
from xml.dom import minidom

# Custom handler to extract nodes, ways (edges), and buildings
class OSMHandler(osm.SimpleHandler):
    def __init__(self):
        osm.SimpleHandler.__init__(self)
        self.nodes = []
        self.ways = []
        self.buildings = []

    # Handle node elements
    def node(self, n):
        self.nodes.append({
            'id': n.id,
            'lat': n.location.lat,
            'lon': n.location.lon
        })

    # Handle way elements
    def way(self, w):
        tags = {tag.k: tag.v for tag in w.tags}

        # Extract highways (edges) based on specific values
        if 'highway' in tags and tags['highway'] in [
            'unclassified', 'residential', 'service', 'living_street',
            'pedestrian', 'footway', 'cycleway', 'path', 'track', 'bridleway', 'steps'
        ]:
            self.ways.append({
                'id': w.id,
                'nodes': [n.ref for n in w.nodes],
                'tags': tags
            })

        # Extract buildings
        if 'building' in tags:
            self.buildings.append({
                'id': w.id,
                'nodes': [n.ref for n in w.nodes],
                'tags': tags
            })

# Initialize the handler and apply it to read the OSM file
handler = OSMHandler()
handler.apply_file('map.osm')

# Create three separate XML trees for nodes, ways, and buildings
nodes_root = ET.Element("osm", version="0.6", generator="python")
ways_root = ET.Element("osm", version="0.6", generator="python")
buildings_root = ET.Element("osm", version="0.6", generator="python")

# Write nodes to nodes.osm
for node in handler.nodes:
    node_element = ET.SubElement(nodes_root, "node", id=str(node['id']), lat=str(node['lat']), lon=str(node['lon']))

# Write ways (edges) to ways.osm
for way in handler.ways:
    way_element = ET.SubElement(ways_root, "way", id=str(way['id']))
    for node_ref in way['nodes']:
        ET.SubElement(way_element, "nd", ref=str(node_ref))
    ET.SubElement(way_element, "tag", k="highway", v=handler.ways[0]['tags']['highway'])

# Write buildings to buildings.osm
for building in handler.buildings:
    building_element = ET.SubElement(buildings_root, "way", id=str(building['id']))
    for node_ref in building['nodes']:
        ET.SubElement(building_element, "nd", ref=str(node_ref))
    if 'building' in building['tags']:
        ET.SubElement(building_element, "tag", k="building", v=building['tags']['building'])
    if 'name' in building['tags']:
        ET.SubElement(building_element, "tag", k="name", v=building['tags']['name'])

# Function to write a pretty-printed XML tree to a file
def write_pretty_xml(tree, filename):
    xml_str = ET.tostring(tree.getroot(), encoding='utf-8', xml_declaration=True)
    pretty_xml = minidom.parseString(xml_str).toprettyxml(indent="  ")
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(pretty_xml)

# Write the trees to separate XML files with pretty-printing
write_pretty_xml(ET.ElementTree(nodes_root), "nodes.osm")
write_pretty_xml(ET.ElementTree(ways_root), "ways.osm")
write_pretty_xml(ET.ElementTree(buildings_root), "buildings.osm")

print("Files created with pretty formatting: nodes.osm, ways.osm, buildings.osm")
