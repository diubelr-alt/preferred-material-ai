def calculate_area(length_ft: float, width_ft: float) -> float:
    return length_ft * width_ft

def calculate_volume(area_sqft: float, depth_in: float) -> float:
    depth_ft = depth_in / 12.0
    return area_sqft * depth_ft

def calculate_tons(volume_cuft: float, density_lbs_per_cuft: float = 145.0) -> float:
    total_lbs = volume_cuft * density_lbs_per_cuft
    return total_lbs / 2000.0

