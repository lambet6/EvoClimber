# If you on a Windows machine with any Python version 
# or an M1 mac with any Python version
# or an Intel Mac with Python > 3.7
# this multi-threaded version does not work
# please use test_ga_single_thread.py on those setups
import fitness

import unittest
from genetic_algorithm import GeneticAlgorithm

class TestGA(unittest.TestCase):
    def testBasicGA(self):
        GeneticAlgorithm.run_Genetic_algorithm(test_pop_size=16, test_gene_count=4, test_GA_iterations=1000, test_sim_iterations=3600)

    def testGAparams(self):
        GeneticAlgorithm.parameter_testing(pop_size_range = [10, 20], gene_count_range = [3, 4], GA_iterations_range = [40, 50], sim_iterations_range = [2400, 3600, 4800])
        GeneticAlgorithm.parameter_testing(pop_size_range = [5, 10], gene_count_range = [3, 4], GA_iterations_range = [10, 20], sim_iterations_range = [2400, 3600])
    
    def testfFitnessFunctions(self):
        GeneticAlgorithm.parameter_testing(gene_count_range=[6], fitness_functions=[fitness.DirectionalFitness()])

    def testAllParams(self):
        GeneticAlgorithm.parameter_testing(pop_size_range = [10, 15, 40], gene_count_range = [3, 4, 8], GA_iterations_range = [1000, 2000], sim_iterations_range = [3600])

    def testcomparefuncts(self):
        GeneticAlgorithm.parameter_testing(pop_size_range = [10, 40], gene_count_range = [3, 8], GA_iterations_range = [2000], 
                                           sim_iterations_range = [3600],
                                           fitness_functions=[fitness.ScaledFitness(), fitness.SmoothedFitness(), fitness.DirectionalFitness()])
        

unittest.main()

