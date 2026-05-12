"""
Road network analytics and metrics computation.
"""

import numpy as np
import networkx as nx
from typing import Dict, List, Tuple, Optional

from backend.config import AnalyticsConfig
from backend.utils.logger import get_logger

logger = get_logger(__name__)


class RoadAnalytics:
    """Computes analytics and metrics for road networks."""

    def __init__(self, config: AnalyticsConfig):
        """
        Initialize road analytics.

        Args:
            config: Analytics configuration
        """
        self.config = config

    def compute_basic_metrics(self, graph: nx.Graph) -> Dict:
        """
        Compute basic graph metrics.

        Args:
            graph: Road network graph

        Returns:
            Dictionary of basic metrics
        """
        metrics = {
            "num_nodes": graph.number_of_nodes(),
            "num_edges": graph.number_of_edges(),
            "num_connected_components": nx.number_connected_components(graph),
            "is_connected": nx.is_connected(graph),
        }

        # Average degree
        if graph.number_of_nodes() > 0:
            degrees = [degree for node, degree in graph.degree()]
            metrics["average_degree"] = float(np.mean(degrees))
            metrics["max_degree"] = int(np.max(degrees))
            metrics["min_degree"] = int(np.min(degrees))
        else:
            metrics["average_degree"] = 0.0
            metrics["max_degree"] = 0
            metrics["min_degree"] = 0

        return metrics

    def compute_connectivity_metrics(self, graph: nx.Graph) -> Dict:
        """
        Compute connectivity metrics.

        Args:
            graph: Road network graph

        Returns:
            Dictionary of connectivity metrics
        """
        if not self.config.compute_connectivity:
            return {}

        metrics = {}

        # Connected components
        components = list(nx.connected_components(graph))
        metrics["num_components"] = len(components)

        if len(components) > 0:
            component_sizes = [len(c) for c in components]
            metrics["largest_component_size"] = int(np.max(component_sizes))
            metrics["average_component_size"] = float(np.mean(component_sizes))

        # Node connectivity (for largest component)
        if graph.number_of_nodes() > 1:
            largest_cc = max(nx.connected_components(graph), key=len)
            subgraph = graph.subgraph(largest_cc)

            if subgraph.number_of_nodes() > 1:
                metrics["node_connectivity"] = nx.node_connectivity(subgraph)
                metrics["edge_connectivity"] = nx.edge_connectivity(subgraph)

        # Clustering coefficient
        if graph.number_of_nodes() > 0:
            metrics["average_clustering"] = float(nx.average_clustering(graph))

        return metrics

    def compute_density_metrics(
        self,
        graph: nx.Graph,
        image_shape: Tuple[int, int]
    ) -> Dict:
        """
        Compute road density metrics.

        Args:
            graph: Road network graph
            image_shape: Shape of the image (height, width)

        Returns:
            Dictionary of density metrics
        """
        if not self.config.compute_density:
            return {}

        metrics = {}

        # Total road length (in pixels)
        total_length = 0
        for u, v, data in graph.edges(data=True):
            total_length += data.get('length', 1)

        metrics["total_road_length_pixels"] = int(total_length)

        # Convert to meters if ratio is provided
        if self.config.pixel_to_meter_ratio != 1.0:
            total_length_meters = total_length * self.config.pixel_to_meter_ratio
            metrics["total_road_length_meters"] = float(total_length_meters)

        # Image area
        image_area = image_shape[0] * image_shape[1]
        metrics["image_area_pixels"] = int(image_area)

        # Road density (length per unit area)
        if image_area > 0:
            metrics["road_density"] = float(total_length / image_area)

        # Node density
        if image_area > 0:
            metrics["node_density"] = float(graph.number_of_nodes() / image_area)

        return metrics

    def compute_tortuosity_metrics(self, graph: nx.Graph) -> Dict:
        """
        Compute path tortuosity metrics.

        Args:
            graph: Road network graph

        Returns:
            Dictionary of tortuosity metrics
        """
        if not self.config.compute_tortuosity:
            return {}

        metrics = {}
        tortuosities = []

        # Compute tortuosity for each edge
        for u, v, data in graph.edges(data=True):
            if 'pos' in graph.nodes[u] and 'pos' in graph.nodes[v]:
                # Euclidean distance
                pos_u = np.array(graph.nodes[u]['pos'])
                pos_v = np.array(graph.nodes[v]['pos'])
                euclidean_dist = np.linalg.norm(pos_u - pos_v)

                # Path length
                path_length = data.get('length', euclidean_dist)

                # Tortuosity = path_length / euclidean_distance
                if euclidean_dist > 0:
                    tortuosity = path_length / euclidean_dist
                    tortuosities.append(tortuosity)

        if tortuosities:
            metrics["average_tortuosity"] = float(np.mean(tortuosities))
            metrics["max_tortuosity"] = float(np.max(tortuosities))
            metrics["min_tortuosity"] = float(np.min(tortuosities))
            metrics["std_tortuosity"] = float(np.std(tortuosities))

        return metrics

    def find_shortest_path(
        self,
        graph: nx.Graph,
        source: int,
        target: int
    ) -> Optional[Dict]:
        """
        Find shortest path between two nodes.

        Args:
            graph: Road network graph
            source: Source node ID
            target: Target node ID

        Returns:
            Dictionary with path information or None if no path exists
        """
        try:
            path = nx.shortest_path(graph, source, target, weight='length')
            path_length = nx.shortest_path_length(graph, source, target, weight='length')

            # Get path coordinates
            path_coords = []
            for node in path:
                if 'pos' in graph.nodes[node]:
                    path_coords.append(graph.nodes[node]['pos'])

            return {
                "path": path,
                "path_length": float(path_length),
                "num_nodes": len(path),
                "coordinates": path_coords,
            }

        except nx.NetworkXNoPath:
            logger.warning(f"No path found between nodes {source} and {target}")
            return None

    def compute_centrality_metrics(self, graph: nx.Graph) -> Dict:
        """
        Compute node centrality metrics.

        Args:
            graph: Road network graph

        Returns:
            Dictionary of centrality metrics
        """
        metrics = {}

        if graph.number_of_nodes() == 0:
            return metrics

        # Degree centrality
        degree_centrality = nx.degree_centrality(graph)
        metrics["max_degree_centrality"] = float(max(degree_centrality.values()))
        metrics["average_degree_centrality"] = float(np.mean(list(degree_centrality.values())))

        # Betweenness centrality (for largest component only, as it's expensive)
        if graph.number_of_nodes() > 1:
            largest_cc = max(nx.connected_components(graph), key=len)
            subgraph = graph.subgraph(largest_cc)

            if subgraph.number_of_nodes() <= 100:  # Only for small graphs
                betweenness = nx.betweenness_centrality(subgraph)
                metrics["max_betweenness_centrality"] = float(max(betweenness.values()))
                metrics["average_betweenness_centrality"] = float(np.mean(list(betweenness.values())))

        return metrics

    def analyze(
        self,
        graph: nx.Graph,
        image_shape: Tuple[int, int]
    ) -> Dict:
        """
        Perform complete analytics on road network.

        Args:
            graph: Road network graph
            image_shape: Shape of the image (height, width)

        Returns:
            Dictionary with all analytics results
        """
        logger.info("Starting road network analytics")

        analytics = {
            "basic_metrics": self.compute_basic_metrics(graph),
            "connectivity_metrics": self.compute_connectivity_metrics(graph),
            "density_metrics": self.compute_density_metrics(graph, image_shape),
            "tortuosity_metrics": self.compute_tortuosity_metrics(graph),
            "centrality_metrics": self.compute_centrality_metrics(graph),
        }

        logger.info("Analytics completed")

        return analytics

    def get_config(self) -> Dict:
        """
        Get analytics configuration.

        Returns:
            Configuration dictionary
        """
        return {
            "pixel_to_meter_ratio": self.config.pixel_to_meter_ratio,
            "compute_connectivity": self.config.compute_connectivity,
            "compute_density": self.config.compute_density,
            "compute_tortuosity": self.config.compute_tortuosity,
        }
