import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
from typing import Dict
from agents.core import Agent


def build_geopandas_nodes(agents: Dict[str, Agent]):
    """Construct a GeoDataFrame for geographic visualization layers."""
    rows = []
    for agent in agents.values():
        rows.append(
            {
                "id": agent.id,
                "type": agent.type,
                "state": agent.metadata.get("region", "Unknown"),
                "status": agent.state,
                "lat": agent.lat,
                "lon": agent.lon,
                "geometry": Point(agent.lon, agent.lat),
            }
        )
    df = pd.DataFrame(rows)
    geo_df = gpd.GeoDataFrame(df, geometry="geometry")
    geo_df.set_crs(epsg=4326, inplace=True)
    return geo_df
