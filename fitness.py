import numpy as np
class FitnessFunction:
    """
    Parent class for fitness functions. 
    Blueprint for fitness functions
    """
    def compute_fitness(self, **kwargs):
        raise NotImplementedError("Must be implemented by subclasses")
    
class BasicFitness(FitnessFunction):
    def compute_fitness(self, distance_to_peak, **kwargs):
        """
        A basic fitness function that calculates the inverse distance from the peak

        Parameters
        ----------
        distance_to_peak : float
            The distance from the creatures final position to the mountain peak

        Returns
        -------
        fit : float between 0 and 1000
            basic fit score
        """
        #avoid divide by zero erros
        if distance_to_peak == 0:
            return 1000
        #inverse distance
        fit = 1 / distance_to_peak

        if fit < 0: 
            return 0
        #cap fit to 1000
        if fit > 1000:
            return 1000
        
        return fit

class ScaledFitness(FitnessFunction):
    def compute_fitness(self, distance_to_peak, distance_travelled, starting_position, peak_position, iterations, iteration_n, **kwargs):
        """
        A fitness function that rewards based on the final distance from the peak and the  total distance travelled (in any direction) 
        The final distance is divided by the starting distance and scaled by the number of iterations so that as the the later generations are rewarded more by getting close to the peak
        The total distance travelled is scaled by the inverse of the iterations so that early generations are rewarded for any movement

        Parameters
        ----------
        distance_to_peak : float
            The distance from the creatures final position to the mountain peak
        
        distance_travelled : float
            Total distance travelled by the creature during the simulation
        
        starting_position : list of floats, coordinates [x,y,z]
            Position of the creature at the start of the simulation
        
        peak_position : list of floats, coordinates [x,y,z]
            Position of the mountain peak

        iterations : int
            Total number of iterations (generations)
        
        iteration_n : int
            the current iteration number (current generation)

        Returns
        -------
        fit : float between 0 and 3
            scaled fit score
        """
        if starting_position is None:
            return 0
        #distance between starting position and the mountain peak
        max_distance = np.linalg.norm(np.array(starting_position) - np.array(peak_position))

        #score based on distance from peak and total distance travelled
        peak_score = 1 - (distance_to_peak / max_distance)
        distance_score = 1 - (distance_travelled / max_distance)

        #scale with the number of iterations
        peak_scale = 1 + (iteration_n/iterations)
        distance_scale = (iterations - iteration_n) / iterations

        fit = peak_scale * peak_score + distance_scale * distance_score
        if fit < 0:
            fit = 0
        
        return fit

class SmoothedFitness(FitnessFunction):
    def compute_fitness(self, smoothness, no_joints, distance_to_peak, starting_position, **kwargs):
        """
        A fitness function that rewards based on the inverse exponential distance, the smoothness of the path travelled and the number of joints
        The reward increases exponentially as the creatures final posiotion approaches the peak
        The less smooth the path is, the lower the fitness
        Less joints receive higher reward

        Parameters
        ----------
        smoothness : float
            Creature's total change in direction over the course of the simulation
        
        no_joints : int
            Numeber of joints the creature has
        
        distance_to_peak : float
            The distance from the creatures final position to the mountain peak

        starting_position : list of floats, coordinates [x,y,z]
            Position of the creature at the start of the simulation

        Returns
        -------
        fit : float between 0 and 1
            smooth fit score        
        """
        if starting_position is None:
            return 0
        
        distance_penalty = 1/10
        joints_penalty = 1/120
        smoothness_penalty = 1/50

        #penalise less smooth and high joint creatures
        fit = (np.exp(-distance_to_peak * distance_penalty)) - 0.1*(1-np.exp(-smoothness * smoothness_penalty)) - 0.1*(1-np.exp(-(no_joints*joints_penalty)))

        if fit < 0:
            fit = 0
        return fit

class DirectionalFitness(FitnessFunction):
    def compute_fitness(self, distance_to_peak, total_travelled_to_peak, **kwargs):
        """
        A fitness function that rewards based on the total distance travelled in the direction of the peak, scaled by the end distance from the peak
        the fit is scaled less and less the closer to the peak

        Parameters
        ----------
        distance_to_peak : float
            The distance from the creatures final position to the mountain peak
        
        total_travelled_to_peak : float
            Total distance travelled by the creature in the direction of the mountain peak during the simulation

        Returns
        -------
        fit : float between 0 and total_travelled_to_peak
            scaled fit score
        """
        #scale the total travelled by the square of the final distance from the peak.
        fit = total_travelled_to_peak / np.square(1 + distance_to_peak)

        if fit < 0:
            fit = 0
        return fit