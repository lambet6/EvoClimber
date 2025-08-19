import os 
import genome
import sys
import creature
import pybullet as p
import time 
import random
import numpy as np
import environment as env

## ... usual starter code to create a sim and floor
def main(csv_file):
    assert os.path.exists(csv_file), "Tried to load " + csv_file + " but it does not exists"

    pid = p.connect(p.GUI)
    p.setPhysicsEngineParameter(enableFileCaching=0)
    p.configureDebugVisualizer(p.COV_ENABLE_GUI, 0)
    env.Environment.create_environment(pid)
    # p.setRealTimeSimulation(1)
    p.resetDebugVisualizerCamera(cameraDistance=15, cameraYaw=30, cameraPitch=-32, cameraTargetPosition=[0,0,0], physicsClientId=pid)


    # generate a random creature
    cr = creature.Creature(gene_count=1)
    dna = genome.Genome.from_csv(csv_file)
    cr.update_dna(dna)
    # save it to XML
    with open('test.urdf', 'w') as f:
        f.write(cr.to_xml())
    # load it into the sim

    # radius = 7
    # x_dist = np.random.uniform(-radius, radius)
    # y1 = np.sqrt(radius**2 - x_dist**2)
    # y = random.choice([y1, -y1])
    # rob1 = p.loadURDF('test.urdf', basePosition=[x_dist, y, 2.5], physicsClientId=pid)
    rob1 = p.loadURDF('test.urdf', basePosition=[-7, -7, 2], physicsClientId=pid)
    
    # p.stepSimulation(physicsClientId=pid)
    # base_lin_velo, base_ang_velo = p.getBaseVelocity(rob1, physicsClientId=pid)

    start_pos, orn = p.getBasePositionAndOrientation(rob1)

    # while np.linalg.norm(base_lin_velo) > 0.01 or np.linalg.norm(base_ang_velo) > 0.01:
    #     p.stepSimulation(physicsClientId=pid)
    #     base_lin_velo, base_ang_velo = p.getBaseVelocity(rob1, physicsClientId=pid)
    #     pos, orn = p.getBasePositionAndOrientation(rob1, physicsClientId=pid)
    #     # check creature hasn't fallen out arena
    #     if pos[2] < -1:
    #         break 

    # time.sleep(2)

    # iterate 
    # elapsed_time = 0
    wait_time = 1.0/240 # seconds
    # total_time = 30 # seconds
    # step = 0
    for i in range(3600):
        p.stepSimulation(physicsClientId=pid)
        # step += 1
        if i % 24 == 0:
            motors = cr.get_motors()
            assert len(motors) == p.getNumJoints(rob1, physicsClientId=pid), "Something went wrong"
            for jid in range(p.getNumJoints(rob1, physicsClientId=pid)):
                mode = p.VELOCITY_CONTROL
                vel = motors[jid].get_output()
                p.setJointMotorControl2(rob1, 
                            jid,  
                            controlMode=mode, 
                            targetVelocity=vel,
                            force=5,
                            physicsClientId=pid)
            new_pos, orn = p.getBasePositionAndOrientation(rob1, physicsClientId=pid)
            #print(new_pos)
            dist_moved = np.linalg.norm(np.asarray(start_pos) - np.asarray(new_pos))
            dist_from_peak = np.linalg.norm(np.asarray([0,0,5]) - np.asarray(new_pos))
            # print(dist_moved)
            print(dist_from_peak)
        time.sleep(wait_time)
        # elapsed_time += wait_time
        # if elapsed_time > total_time:
        #     break

    print("TOTAL DISTANCE MOVED:", dist_moved)
    print("TOTAL DISTANCE FROM PEAK:", dist_from_peak)
    

    size = 100
    scale = 1
    fit = size * np.exp(-dist_from_peak / scale)
    print("Fitness = :", fit)

# main('elite_594.csv')
main('bestfit_ScaledFitness_10_8_2000_36001608.csv')


if __name__ == "__main__":
    assert len(sys.argv) == 2, "Usage: python playback_test.py csv_filename"
    main(sys.argv[1])

