import random
import cv2
import numpy as np


class CarDrivingGame:
    def __init__(self, width=500, height=700):
        self.width = width
        self.height = height

        self.road_left = int(width * 0.2)
        self.road_right = int(width * 0.8)
        self.road_width = self.road_right - self.road_left

        self.car_width = 60
        self.car_height = 100
        self.car_x = width // 2 - self.car_width // 2
        self.car_y = height - self.car_height - 30

        self.obstacles = []
        self.obstacle_width = 60
        self.obstacle_height = 100
        self.obstacle_speed = 8
        self.spawn_timer = 0
        self.spawn_interval = 40

        self.score = 0
        self.game_over = False
        self.frame_count = 0
        self.lane_offset = 0

    def reset(self):
        self.__init__(self.width, self.height)

    def update_car_position(self, hand_x_ratio):
        if hand_x_ratio is None or self.game_over:
            return
        target_x = self.road_left + int(hand_x_ratio * self.road_width) - self.car_width // 2
        target_x = max(self.road_left, min(target_x, self.road_right - self.car_width))
        self.car_x += int((target_x - self.car_x) * 0.35)

    def spawn_obstacle(self):
        obs_x = random.randint(self.road_left, self.road_right - self.obstacle_width)
        self.obstacles.append({"x": obs_x, "y": -self.obstacle_height})

    def update_obstacles(self):
        if self.game_over:
            return

        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_obstacle()
            self.spawn_timer = 0

        for obs in self.obstacles:
            obs["y"] += self.obstacle_speed

        passed = [o for o in self.obstacles if o["y"] > self.height]
        self.score += len(passed)
        self.obstacles = [o for o in self.obstacles if o["y"] <= self.height]

        self.frame_count += 1
        if self.frame_count % 300 == 0:
            self.obstacle_speed += 1
            self.spawn_interval = max(15, self.spawn_interval - 3)

        self.check_collision()

    def check_collision(self):
        car_rect = (self.car_x, self.car_y, self.car_width, self.car_height)
        for obs in self.obstacles:
            obs_rect = (obs["x"], obs["y"], self.obstacle_width, self.obstacle_height)
            if self._rects_overlap(car_rect, obs_rect):
                self.game_over = True
                break

    @staticmethod
    def _rects_overlap(r1, r2):
        x1, y1, w1, h1 = r1
        x2, y2, w2, h2 = r2
        return x1 < x2 + w2 and x1 + w1 > x2 and y1 < y2 + h2 and y1 + h1 > y2

    def draw(self):
        canvas = np.full((self.height, self.width, 3), (40, 40, 40), dtype=np.uint8)

        cv2.rectangle(canvas, (self.road_left, 0), (self.road_right, self.height), (60, 60, 60), -1)

        self.lane_offset = (self.lane_offset + self.obstacle_speed) % 60
        for y in range(-60, self.height, 60):
            yy = y + self.lane_offset
            cv2.rectangle(canvas, (self.width // 2 - 5, yy), (self.width // 2 + 5, yy + 30), (255, 255, 255), -1)

        for obs in self.obstacles:
            top_left = (obs["x"], obs["y"])
            bottom_right = (obs["x"] + self.obstacle_width, obs["y"] + self.obstacle_height)
            cv2.rectangle(canvas, top_left, bottom_right, (0, 0, 220), -1)
            cv2.rectangle(canvas, top_left, bottom_right, (0, 0, 0), 2)

        car_color = (0, 200, 0) if not self.game_over else (100, 100, 100)
        car_tl = (self.car_x, self.car_y)
        car_br = (self.car_x + self.car_width, self.car_y + self.car_height)
        cv2.rectangle(canvas, car_tl, car_br, car_color, -1)
        cv2.rectangle(canvas, car_tl, car_br, (0, 0, 0), 2)

        cv2.putText(canvas, f"Score: {self.score}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        if self.game_over:
            cv2.putText(canvas, "GAME OVER", (self.width // 2 - 120, self.height // 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)
            cv2.putText(canvas, "Press 'r' to restart", (self.width // 2 - 130, self.height // 2 + 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        return canvas
