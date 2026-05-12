"""
Graph extraction from skeleton images.
"""

import numpy as np
import networkx as nx
from scipy import ndimage
from typing import Tuple, List, Set
from collections import deque

from backend.config import GraphConfig
from backend.utils.logger import get_logger

logger = get_logger(__name__)


class GraphBuilder:
    """Extracts road network graph from skeleton images."""

    def __init__(self, config: GraphConfig):
        """
        Initialize graph builder.

        Args:
            config: Graph extraction configuration
        """
        self.config = config

    def find_junctions_and_endpoints(
        self,
        skeleton: np.ndarray
    ) -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:
        """
        Find junction points (degree > 2) and endpoints (degree = 1) in skeleton.

        Args:
            skeleton: Binary skeleton image

        Returns:
            Tuple of (junctions, endpoints)
        """
        # Convert to binary
        binary_skel = (skeleton > 0).astype(np.uint8)

        # Count neighbors for each pixel
        kernel = np.array([[1, 1, 1],
                          [1, 0, 1],
                          [1, 1, 1]], dtype=np.uint8)

        neighbor_count = ndimage.convolve(binary_skel, kernel, mode='constant')

        # Find junctions (3 or more neighbors) and endpoints (1 neighbor)
        junctions = []
        endpoints = []

        skeleton_pixels = np.argwhere(binary_skel > 0)

        for y, x in skeleton_pixels:
            neighbors = neighbor_count[y, x]
            if neighbors >= 3:
                junctions.append((y, x))
            elif neighbors == 1:
                endpoints.append((y, x))

        logger.info(f"Found {len(junctions)} junctions and {len(endpoints)} endpoints")

        return junctions, endpoints

    def trace_edge(
        self,
        skeleton: np.ndarray,
        start: Tuple[int, int],
        visited: Set[Tuple[int, int]],
        key_points: Set[Tuple[int, int]]
    ) -> List[Tuple[int, int]]:
        """
        Trace an edge from a starting point until reaching another key point.

        Args:
            skeleton: Binary skeleton image
            start: Starting point (y, x)
            visited: Set of already visited points
            key_points: Set of junction and endpoint coordinates

        Returns:
            List of points along the edge
        """
        binary_skel = (skeleton > 0).astype(np.uint8)
        h, w = binary_skel.shape

        path = [start]
        current = start
        visited.add(start)

        while True:
            # Get 8-connected neighbors
            neighbors = []
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    if dy == 0 and dx == 0:
                        continue

                    new_y, new_x = current[0] + dy, current[1] + dx

                    if 0 <= new_y < h and 0 <= new_x < w:
                        if binary_skel[new_y, new_x] > 0 and (new_y, new_x) not in visited:
                            neighbors.append((new_y, new_x))

            # No unvisited neighbors - end of path
            if not neighbors:
                break

            # Choose next point
            next_point = neighbors[0]
            path.append(next_point)
            visited.add(next_point)
            current = next_point

            # Stop if we reached another key point
            if current in key_points and current != start:
                break

        return path

    def build_graph(self, skeleton: np.ndarray) -> Tuple[nx.Graph, dict]:
        """
        Build NetworkX graph from skeleton image.

        Args:
            skeleton: Binary skeleton image

        Returns:
            Tuple of (graph, extraction_stats)
        """
        logger.info("Building graph from skeleton")

        # Find key points
        junctions, endpoints = self.find_junctions_and_endpoints(skeleton)
        key_points = set(junctions + endpoints)

        # Initialize graph
        graph = nx.Graph()

        # Add nodes for key points
        node_id = 0
        point_to_node = {}

        for point in key_points:
            graph.add_node(node_id, pos=point, type='junction' if point in junctions else 'endpoint')
            point_to_node[point] = node_id
            node_id += 1

        # Trace edges between key points
        visited = set()
        edges_added = 0

        for start_point in key_points:
            if start_point in visited:
                continue

            # Get neighbors of start point
            binary_skel = (skeleton > 0).astype(np.uint8)
            h, w = binary_skel.shape

            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    if dy == 0 and dx == 0:
                        continue

                    new_y, new_x = start_point[0] + dy, start_point[1] + dx

                    if 0 <= new_y < h and 0 <= new_x < w:
                        if binary_skel[new_y, new_x] > 0 and (new_y, new_x) not in visited:
                            # Trace edge
                            path = self.trace_edge(skeleton, (new_y, new_x), visited, key_points)

                            if len(path) >= 2:
                                end_point = path[-1]

                                # Add edge if it connects two key points
                                if end_point in key_points:
                                    start_node = point_to_node[start_point]
                                    end_node = point_to_node[end_point]

                                    # Calculate edge length
                                    edge_length = len(path)

                                    # Only add if meets minimum length requirement
                                    if edge_length >= self.config.min_edge_length:
                                        graph.add_edge(
                                            start_node,
                                            end_node,
                                            length=edge_length,
                                            path=path
                                        )
                                        edges_added += 1

        # Simplify graph if enabled
        if self.config.simplify_graph:
            graph = self.simplify_graph_structure(graph)

        # Merge nearby nodes if threshold is set
        if self.config.node_distance_threshold > 0:
            graph = self.merge_nearby_nodes(graph, self.config.node_distance_threshold)

        stats = {
            "num_nodes": graph.number_of_nodes(),
            "num_edges": graph.number_of_edges(),
            "num_junctions": len(junctions),
            "num_endpoints": len(endpoints),
            "edges_added": edges_added,
        }

        logger.info(f"Graph built: {stats}")

        return graph, stats

    def simplify_graph_structure(self, graph: nx.Graph) -> nx.Graph:
        """
        Simplify graph by removing degree-2 nodes.

        Args:
            graph: Input graph

        Returns:
            Simplified graph
        """
        simplified = graph.copy()

        # Find degree-2 nodes
        degree_2_nodes = [node for node, degree in simplified.degree() if degree == 2]

        for node in degree_2_nodes:
            neighbors = list(simplified.neighbors(node))
            if len(neighbors) == 2:
                # Merge edges
                n1, n2 = neighbors

                # Combine edge lengths
                length1 = simplified[node][n1].get('length', 1)
                length2 = simplified[node][n2].get('length', 1)
                total_length = length1 + length2

                # Remove node and add direct edge
                simplified.remove_node(node)
                simplified.add_edge(n1, n2, length=total_length)

        logger.debug(f"Simplified graph: removed {len(degree_2_nodes)} degree-2 nodes")

        return simplified

    def merge_nearby_nodes(
        self,
        graph: nx.Graph,
        distance_threshold: int
    ) -> nx.Graph:
        """
        Merge nodes that are close to each other.

        Args:
            graph: Input graph
            distance_threshold: Maximum distance to merge nodes

        Returns:
            Graph with merged nodes
        """
        merged = graph.copy()
        nodes_to_merge = []

        # Find pairs of nearby nodes
        nodes = list(merged.nodes())
        for i, node1 in enumerate(nodes):
            for node2 in nodes[i + 1:]:
                if 'pos' in merged.nodes[node1] and 'pos' in merged.nodes[node2]:
                    pos1 = np.array(merged.nodes[node1]['pos'])
                    pos2 = np.array(merged.nodes[node2]['pos'])

                    distance = np.linalg.norm(pos1 - pos2)

                    if distance <= distance_threshold:
                        nodes_to_merge.append((node1, node2))

        # Merge nodes
        for node1, node2 in nodes_to_merge:
            if node1 in merged and node2 in merged:
                # Merge node2 into node1
                for neighbor in list(merged.neighbors(node2)):
                    if neighbor != node1:
                        merged.add_edge(node1, neighbor)

                merged.remove_node(node2)

        logger.debug(f"Merged {len(nodes_to_merge)} pairs of nearby nodes")

        return merged

    def get_config(self) -> dict:
        """
        Get graph extraction configuration.

        Returns:
            Configuration dictionary
        """
        return {
            "node_distance_threshold": self.config.node_distance_threshold,
            "min_edge_length": self.config.min_edge_length,
            "simplify_graph": self.config.simplify_graph,
        }
