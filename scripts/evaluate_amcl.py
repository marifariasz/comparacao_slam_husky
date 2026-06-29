#!/usr/bin/env python3
import rospy
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import tf.transformations as tft
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav_msgs.msg import Odometry
import message_filters

class AMCLevaluator:
    def __init__(self):
        rospy.init_node('evaluate_amcl', anonymous=True)
        
        self.amcl_sub = message_filters.Subscriber('/amcl_pose', PoseWithCovarianceStamped)
        self.gt_sub = message_filters.Subscriber('/gazebo_ground_truth/odom', Odometry)
        
        # Sincroniza as mensagens por tempo
        self.ts = message_filters.ApproximateTimeSynchronizer([self.amcl_sub, self.gt_sub], queue_size=10, slop=0.2)
        self.ts.registerCallback(self.callback)
        
        self.amcl_traj = []
        self.gt_traj = []
        self.errors = []
        self.orientation_errors = []
        
        # Nome do mapa (para salvar os arquivos sem sobrescrever)
        self.map_name = rospy.get_param('~map_name', 'default_map')

        rospy.on_shutdown(self.on_shutdown)
        rospy.loginfo("Avaliador do AMCL iniciado. Ande com o robo e depois aperte Ctrl+C para ver os resultados.")

    def callback(self, amcl_msg, gt_msg):
        # Posições
        ax = amcl_msg.pose.pose.position.x
        ay = amcl_msg.pose.pose.position.y
        gx = gt_msg.pose.pose.position.x
        gy = gt_msg.pose.pose.position.y
        
        self.amcl_traj.append((ax, ay))
        self.gt_traj.append((gx, gy))
        
        # Erro pontual
        err = math.hypot(ax - gx, ay - gy)
        self.errors.append(err)

        # Erro de orientação
        aq = amcl_msg.pose.pose.orientation
        gq = gt_msg.pose.pose.orientation
        
        _, _, ayaw = tft.euler_from_quaternion([aq.x, aq.y, aq.z, aq.w])
        _, _, gyaw = tft.euler_from_quaternion([gq.x, gq.y, gq.z, gq.w])
        
        # Erro de orientação (normalizado entre -pi e pi)
        err_yaw = math.atan2(math.sin(ayaw - gyaw), math.cos(ayaw - gyaw))
        self.orientation_errors.append(abs(err_yaw))

    def on_shutdown(self):
        if not self.errors:
            rospy.logwarn("Nenhum dado recebido. Certifique-se de que /amcl_pose e /gazebo_ground_truth/odom estao ativos.")
            return
        
        rmse = np.sqrt(np.mean(np.square(self.errors)))
        final_err = self.errors[-1]
        
        rmse_yaw = np.sqrt(np.mean(np.square(self.orientation_errors)))
        final_err_yaw = self.orientation_errors[-1]
        
        rospy.loginfo("================ RESULTADOS AMCL ===============")
        rospy.loginfo(f"Total de amostras: {len(self.errors)}")
        rospy.loginfo(f"RMSE de Posicao: {rmse:.4f} m")
        rospy.loginfo(f"Erro Final de Posicao: {final_err:.4f} m")
        rospy.loginfo(f"RMSE de Orientacao: {rmse_yaw:.4f} rad")
        rospy.loginfo(f"Erro Final de Orientacao: {final_err_yaw:.4f} rad")
        rospy.loginfo("================================================")
        
        # Gerar grafico
        amcl_arr = np.array(self.amcl_traj)
        gt_arr = np.array(self.gt_traj)
        
        plt.figure(figsize=(8,6))
        plt.plot(gt_arr[:,0], gt_arr[:,1], 'k--', label="Ground Truth")
        plt.plot(amcl_arr[:,0], amcl_arr[:,1], 'b-', label="Estimativa AMCL")
        plt.legend()
        plt.title(f"Trajetoria AMCL vs Ground Truth ({self.map_name})")
        plt.xlabel("X (m)")
        plt.ylabel("Y (m)")
        plt.grid()
        
        img_path = f"/ws/src/comparacao_slam_husky/amcl_traj_{self.map_name}.png"
        plt.savefig(img_path)
        rospy.loginfo(f"Grafico salvo em {img_path}")

        # Salvar dados em CSV
        import csv
        csv_path = f"/ws/src/comparacao_slam_husky/amcl_data_{self.map_name}.csv"
        with open(csv_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['amcl_x', 'amcl_y', 'gt_x', 'gt_y', 'pos_error', 'yaw_error', 'rmse_pos', 'final_err_pos', 'rmse_yaw', 'final_err_yaw'])
            for i in range(len(self.errors)):
                row = [
                    self.amcl_traj[i][0], self.amcl_traj[i][1],
                    self.gt_traj[i][0], self.gt_traj[i][1],
                    self.errors[i], self.orientation_errors[i]
                ]
                if i == 0:
                    row.extend([rmse, final_err, rmse_yaw, final_err_yaw])
                
                writer.writerow(row)
        rospy.loginfo(f"Dados salvos em {csv_path}")

if __name__ == '__main__':
    try:
        AMCLevaluator()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
