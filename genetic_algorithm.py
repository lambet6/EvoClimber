import population
import simulation 
import genome 
import creature 
import numpy as np
import pandas as pd
import fitness

class GeneticAlgorithm():
    """"
    Refactored to its own class
    """
    @staticmethod
    def run_Genetic_algorithm(test_pop_size=10, test_gene_count=3, test_GA_iterations=1000, test_sim_iterations=2400, fitness_function=fitness.BasicFitness()):
        """"
        Runs the genetic algorithm with the given parameters. The fitness function used will be the one passed here

        Parameters
        ----------
        test_pop_size : int
            population size
        
        test_gene_count : int
            gene count
        
        test_GA_iterations : int
            The number of generations to iterate over
           
        test_sim_iterations : int
            The number of iterations pybullet simulation is run for per creature
        
        fitness_function : fitness class object
            the type of fitness function to use

        Returns
        -------
        best_gen_fit : float >= 0
            best fitness score acheived by the algorithm

        avg_pop_fits : list of length test_GA_iterations
            a list of the average fitness score for each generation 
        """
        pop = population.Population(pop_size=test_pop_size, 
                                    gene_count=test_gene_count)
        sim = simulation.ThreadedSim(pool_size=16)
        best_gen_fit = 0
        avg_pop_fits = []
        for iteration in range(test_GA_iterations):
            sim.eval_population(pop, iterations=test_sim_iterations)            
            fits = [fitness_function.compute_fitness(
                        distance_to_peak=cr.get_distance_from_peak(peak=[0, 0, 5]),
                        distance_travelled=cr.get_distance_travelled(),
                        starting_position=cr.get_start_position(),
                        peak_position=[0, 0, 5],
                        iterations=test_GA_iterations,
                        iteration_n=iteration,
                        smoothness=cr.calculate_smoothness(),
                        no_joints=len(cr.get_expanded_links()),
                        total_travelled_to_peak=cr.total_travelled_to_peak()
                    )
                    for cr in pop.creatures]
            
            links = [len(cr.get_expanded_links()) for cr in pop.creatures]        
            avg_pop_fits.append(np.round(np.mean(fits), 3))
            print(iteration, "fittest:", np.round(np.max(fits), 3), 
                  "mean:", np.round(np.mean(fits), 3), "mean links", np.round(np.mean(links)), "max links", np.round(np.max(links)))       
            fit_map = population.Population.get_fitness_map(fits)
            new_creatures = []
            for i in range(len(pop.creatures)):
                p1_ind = population.Population.select_parent(fit_map)
                p2_ind = population.Population.select_parent(fit_map)
                p1 = pop.creatures[p1_ind]
                p2 = pop.creatures[p2_ind]
                # now we have the parents!
                dna = genome.Genome.crossover(p1.dna, p2.dna)
                dna = genome.Genome.point_mutate(dna, rate=0.1, amount=0.25)
                dna = genome.Genome.shrink_mutate(dna, rate=0.25)
                dna = genome.Genome.grow_mutate(dna, rate=0.1)
                cr = creature.Creature(1)
                cr.update_dna(dna)
                new_creatures.append(cr)
            # elitism
            max_fit = np.max(fits)
            for cr in pop.creatures:
                cr_dist_from_peak = cr.get_distance_from_peak(peak=[0,0,5])
                #call the fitness function using the class that was passed in 
                fit = fitness_function.compute_fitness(distance_to_peak=cr.get_distance_from_peak(peak=[0, 0, 5]),
                                            distance_travelled=cr.get_distance_travelled(),
                                            starting_position=cr.get_start_position(),
                                            peak_position=[0, 0, 5],
                                            iterations=test_GA_iterations,
                                            iteration_n=iteration,
                                            smoothness = cr.calculate_smoothness(),
                                            no_joints = len(cr.get_expanded_links()),
                                            total_travelled_to_peak = cr.total_travelled_to_peak())

                if fit == max_fit:
                    new_cr = creature.Creature(1)
                    new_cr.update_dna(cr.dna)
                    new_creatures[0] = new_cr
                    print(f"total travelled to peak: {cr.total_travelled_to_peak()}")
                    print(f"dist to peak: {cr_dist_from_peak}")
                    
                    # Each time a new highest fitness is found, save the creature to a csv
                    if fit > best_gen_fit:    
                        filename = "bestfit_"+fitness_function.__class__.__name__+"_"+str(test_pop_size)+"_"+str(test_gene_count)+"_"+str(test_GA_iterations)+"_"+str(test_sim_iterations)+"_"+str(iteration)+".csv"
                        genome.Genome.to_csv(cr.dna, filename)
                        best_gen_fit = fit
                        print("best gen fitness = ", fit) 
                    break
            #new generation
            pop.creatures = new_creatures

        print(f'GA complete with - \n population size = {test_pop_size} \n gene count = {test_gene_count} \n population iterations = {test_GA_iterations} \n pybullet sim iterations = {test_sim_iterations}, \n best distance from peak = {best_gen_fit}')
        return best_gen_fit, avg_pop_fits

    @staticmethod    
    def parameter_testing(pop_size_range = [10], gene_count_range = [3], GA_iterations_range = [500], sim_iterations_range = [2400], fitness_functions = [fitness.BasicFitness()]):
        """
        Cycles through all combinations of the given parameters and tests the genetic algorithm for each one
        The results from each are written to a csv file

        Parameters
        ----------
        pop_size_range : list of ints
            population sizes to test
        
        gene_count_range : list of ints
            gene counts to test
        
        GA_iterations_range : list of ints
            number of generations to test
           
        sim_iterations_range : list of ints
            simulation iterations to test
        
        fitness_function : list of fitness class objects
            fitness functions to test 

        Returns
        -------
        results : list of dictionaries
            the results from each test. Each result is stored in a dictionary
        """
        results = []
        total_iters = len(pop_size_range) * len(gene_count_range) * len(GA_iterations_range) * len(sim_iterations_range) * len(fitness_functions)
        it = 1
        for fitness_function in fitness_functions: 
            print(f"testing {fitness_function.__class__.__name__}")   
            for pop_size in pop_size_range:
                for gene_count in gene_count_range:
                    for GA_iterations in GA_iterations_range:
                        for sim_iterations in sim_iterations_range:
                            best_gen_fit, avg_pop_fits = GeneticAlgorithm.run_Genetic_algorithm(test_pop_size=pop_size, 
                                                    test_gene_count=gene_count, 
                                                    test_GA_iterations=GA_iterations, 
                                                    test_sim_iterations=sim_iterations,
                                                    fitness_function=fitness_function)
                            results.append({
                                'fitness_function': fitness_function.__class__.__name__,
                                'pop_size': pop_size,
                                'gene_count': gene_count,
                                'GA_iterations': GA_iterations,
                                'sim_iterations': sim_iterations,
                                'best_fitness': best_gen_fit,
                                'avg_pop_fits': avg_pop_fits
                            })
                            print(f"{it} / {total_iters} parameter combinations tested")
                            it = it + 1
        # Convert results to DataFrame
        df = pd.DataFrame(results)
        # Save results to CSV for further analysis
        df.to_csv('experiment_results.csv', index=False)

        return results
    

        
