def calculate_green_time(vehicle_count):

    if vehicle_count <= 20:
        return 10

    elif vehicle_count <= 50:
        return 20

    elif vehicle_count <= 80:
        return 30

    else:
        return 40