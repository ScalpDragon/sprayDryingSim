# Summary:
# This script simulates a spray drying process to calculate Critical Quality Attributes (CQAs) 
# like particle size, residual moisture, and yield based on inlet temperature, feed rate, and pressure.
# It has been modified to include a visual output using matplotlib to display the results of test scenarios.

import matplotlib.pyplot as plt
import numpy as np

class SprayDryerSimulator:
    def __init__(self):
        # System Constants (k-values) calibrated for a generic pharmaceutical ASD
        self.k_nozzle = 15.0      # Atomization constant
        self.k_moisture = 40.0    # Drying capacity constant
        self.max_yield = 95.0     # Maximum theoretical yield (%)
        
        # Critical Thresholds
        self.moisture_limit = 5.0 # Max acceptable moisture (%)
        self.degradation_temp = 180.0 # Temp where thermal degradation begins (C)

    def calculate_outputs(self, inlet_temp_c, feed_rate_ml_min, pressure_bar):
        """
        Calculates the CQAs based on standard spray drying physics.
        """
        # 1. Calculate Particle Size (microns)
        # Prevent division by zero if pressure is 0
        safe_pressure = max(pressure_bar, 0.1) 
        particle_size = self.k_nozzle * (feed_rate_ml_min / (safe_pressure ** 0.5))
        
        # 2. Calculate Residual Moisture (%)
        # Base moisture + moisture load (feed rate / heat energy)
        residual_moisture = 0.5 + (self.k_moisture * (feed_rate_ml_min / inlet_temp_c))
        
        # 3. Calculate Yield (%)
        current_yield = self.max_yield
        warnings = []

        # --- Penalty: Wet Wall Deposition ---
        if residual_moisture > self.moisture_limit:
            # Exponential yield loss as it gets wetter and stickier
            wet_penalty = (residual_moisture - self.moisture_limit) * 8.5
            current_yield -= wet_penalty
            warnings.append("WARNING: Wet Wall Deposition (Moisture too high)")

        # --- Penalty: Thermal Degradation ---
        if inlet_temp_c > self.degradation_temp:
            # Yield loss due to product melting/charring onto the walls
            thermal_penalty = (inlet_temp_c - self.degradation_temp) * 1.2
            current_yield -= thermal_penalty
            warnings.append("WARNING: Thermal Degradation / Melting Risk")

        # --- Penalty: Nozzle Clogging Risk ---
        if pressure_bar < 0.5:
             warnings.append("WARNING: Severe Nozzle Clogging Risk (Pressure too low)")

        # Ensure yield doesn't drop below 0
        current_yield = max(current_yield, 0.0)

        return {
            "particle_size_um": round(particle_size, 2),
            "residual_moisture_pct": round(residual_moisture, 2),
            "yield_pct": round(current_yield, 2),
            "status_flags": warnings if warnings else ["Process Stable"]
        }

# --- Example Execution ---
if __name__ == "__main__":
    simulator = SprayDryerSimulator()
    
    print("Test 1: Optimal Parameters")
    result1 = simulator.calculate_outputs(inlet_temp_c=120, feed_rate_ml_min=10, pressure_bar=3.0)
    print(result1)
    
    print("\nTest 2: Wet Wall Failure (Feed rate too high)")
    result2 = simulator.calculate_outputs(inlet_temp_c=120, feed_rate_ml_min=25, pressure_bar=3.0)
    print(result2)

    print("\nTest 3: Thermal Degradation (Temp too high)")
    result3 = simulator.calculate_outputs(inlet_temp_c=200, feed_rate_ml_min=10, pressure_bar=3.0)
    print(result3)

    # --- Visualization ---
    def plot_results(labels, results):
        """
        Helper method to generate a grouped bar chart of the simulation results.
        """
        particle_sizes = [r["particle_size_um"] for r in results]
        moistures = [r["residual_moisture_pct"] for r in results]
        yields = [r["yield_pct"] for r in results]

        x = np.arange(len(labels))
        width = 0.25

        fig, ax = plt.subplots(figsize=(10, 6))
        rects1 = ax.bar(x - width, particle_sizes, width, label='Particle Size (um)')
        rects2 = ax.bar(x, moistures, width, label='Residual Moisture (%)')
        rects3 = ax.bar(x + width, yields, width, label='Yield (%)')

        ax.set_ylabel('Metrics Values')
        ax.set_title('Spray Drying Simulation Results by Test Case')
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.legend()

        ax.bar_label(rects1, padding=3)
        ax.bar_label(rects2, padding=3)
        ax.bar_label(rects3, padding=3)

        fig.tight_layout()
        plt.show()

    labels = ['Optimal', 'Wet Wall', 'Thermal Deg.']
    results = [result1, result2, result3]
    plot_results(labels, results)