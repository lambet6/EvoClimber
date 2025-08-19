import genome 
from xml.dom.minidom import getDOMImplementation
from enum import Enum
import numpy as np

class MotorType(Enum):
    PULSE = 1
    SINE = 2

class Motor:
    def __init__(self, control_waveform, control_amp, control_freq):
        if control_waveform <= 0.5:
            self.motor_type = MotorType.PULSE
        else:
            self.motor_type = MotorType.SINE
        self.amp = control_amp
        self.freq = control_freq
        self.phase = 0
    

    def get_output(self):
        self.phase = (self.phase + self.freq) % (np.pi * 2)
        if self.motor_type == MotorType.PULSE:
            if self.phase < np.pi:
                output = 1
            else:
                output = -1
            
        if self.motor_type == MotorType.SINE:
            output = np.sin(self.phase)
        
        return output 

class Creature:
    def __init__(self, gene_count):
        self.spec = genome.Genome.get_gene_spec()
        self.dna = genome.Genome.get_random_genome(len(self.spec), gene_count)
        self.flat_links = None
        self.exp_links = None
        self.motors = None
        self.start_position = None
        self.last_position = None
        self.headings = []
        self.total_distance_towards_peak = 0.0

    def get_flat_links(self):
        if self.flat_links == None:
            gdicts = genome.Genome.get_genome_dicts(self.dna, self.spec)
            self.flat_links = genome.Genome.genome_to_links(gdicts)
        return self.flat_links
    
    def get_expanded_links(self):
        self.get_flat_links()
        if self.exp_links is not None:
            return self.exp_links
        
        exp_links = [self.flat_links[0]]
        genome.Genome.expandLinks(self.flat_links[0], 
                                self.flat_links[0].name, 
                                self.flat_links, 
                                exp_links)
        self.exp_links = exp_links
        return self.exp_links

    def to_xml(self):
        self.get_expanded_links()
        domimpl = getDOMImplementation()
        adom = domimpl.createDocument(None, "start", None)
        robot_tag = adom.createElement("robot")
        for link in self.exp_links:
            robot_tag.appendChild(link.to_link_element(adom))
        first = True
        for link in self.exp_links:
            if first:# skip the root node! 
                first = False
                continue
            robot_tag.appendChild(link.to_joint_element(adom))
        robot_tag.setAttribute("name", "pepe") #  choose a name!
        return '<?xml version="1.0"?>' + robot_tag.toprettyxml()

    def get_motors(self):
        self.get_expanded_links()
        if self.motors == None:
            motors = []
            for i in range(1, len(self.exp_links)):
                l = self.exp_links[i]
                m = Motor(l.control_waveform, l.control_amp,  l.control_freq)
                motors.append(m)
            self.motors = motors 
        return self.motors 
    
    def update_position(self, pos):
        if self.start_position == None:
            self.start_position = pos
        else:
            self.last_position = pos
    
    def update_heading(self, pos):
        """calculates the direction the creature is heading in and stores it in self.headings"""
        if self.last_position == None:
            return
        direction_vector = np.asarray(self.last_position) - np.asarray(pos)
        # Calculate the Euclidean norm of the direction vector
        norm = np.linalg.norm(direction_vector)
        if norm == 0:  # To handle the case where there is no movement
            heading_vector = np.zeros_like(direction_vector)
        else:
            heading_vector = direction_vector / norm
        self.headings.append(heading_vector)
    
    def update_peak_distance(self, peak, pos):
        """
        calculates how far the creature has moved in the direction of the mountain peak since the last update and adds it to self.total_distance_towards_peak
        use total_travelled_to_peak() to get the total
        """
        if self.last_position == None:
            return 
        peak_direction = np.asarray(peak) - np.asarray(pos)
        peak_direction = peak_direction / np.linalg.norm(peak_direction)

        # Calculate the movement vector
        movement_vector = np.asarray(self.last_position) - np.asarray(pos)

        # Project the movement vector onto the peak direction vector
        distance_towards_peak = np.dot(movement_vector, peak_direction)
        
        # Accumulate the distance traveled towards the peak
        self.total_distance_towards_peak += max(0, distance_towards_peak)  # Ignore negative projections

    def get_start_position(self):
        return self.start_position

    def get_distance_travelled(self):
        if self.start_position is None or self.last_position is None:
            return 0
        p1 = np.asarray(self.start_position)
        p2 = np.asarray(self.last_position)
        dist = np.linalg.norm(p1-p2)
        return dist

    
    def get_distance_from_peak(self, peak):
        """returns the distance of the creature from the given mountain peak"""
        p1 = np.asarray(peak)
        p2 =  np.asarray([-7, -7, 0]) if self.last_position is None else np.asarray(self.last_position)
        dist = np.linalg.norm(p1-p2)
        return dist 
    
    def calculate_smoothness(self):
        """
        calculates how much the direction of movement changed by summing all the changes in direction of the creature
        from one timestep to the next 
        returns the total changes
        """
        changes = []
        if len(self.headings) < 2:
            return []
        for i in range(1, len(self.headings)):
            change = np.linalg.norm(np.array(self.headings[i]) - np.array(self.headings[i-1]))
            changes.append(change)
        smoothness = np.sum(changes)
        return smoothness
    
    def total_travelled_to_peak(self):
        """returns the total distance that the creature has travelled in the direction of the mountain peak"""
        return self.total_distance_towards_peak

    def update_dna(self, dna):
        self.dna = dna
        self.flat_links = None
        self.exp_links = None
        self.motors = None
        self.start_position = None
        self.last_position = None