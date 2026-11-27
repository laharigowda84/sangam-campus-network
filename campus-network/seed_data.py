# seed_data.py
# ------------------------------------------------------------
# Fills the app with sample students, connections and posts so the
# demo has something to show. Run once:   python seed_data.py
# Every sample account's password is: pass123
# It will NOT overwrite existing data unless you add --reset:
#     python seed_data.py --reset
# ------------------------------------------------------------

import os
import sys

import storage
from engine.network import CampusNetwork

STUDENTS = [
    ["amit", "Amit Sharma", "B.Tech CSE (AIML)", "3", "Loves ML and chess.", "Python, ML, DSA"],
    ["riya", "Riya Nair", "B.Tech CSE (AIML)", "3", "Building a study-planner app.", "Python, Flask, UI"],
    ["karan", "Karan Mehta", "B.Tech ECE", "3", "Robotics club lead.", "C, Arduino, IoT"],
    ["neha", "Neha Rao", "B.Tech CSE", "2", "Competitive programmer.", "C++, Graphs, DP"],
    ["arjun", "Arjun Das", "B.Tech EECS", "3", "Web dev and open source.", "JavaScript, React"],
    ["sneha", "Sneha Iyer", "B.Tech CSE (AIML)", "2", "Into computer vision.", "Python, OpenCV"],
    ["rahul", "Rahul Verma", "B.Tech EECS", "4", "Embedded systems intern.", "C, RTOS"],
    ["kavya", "Kavya Reddy", "B.Tech CSE", "3", "Design + code.", "Figma, HTML, CSS"],
]

CONNECTIONS = [
    ["amit", "riya"], ["riya", "karan"], ["karan", "neha"],
    ["amit", "sneha"], ["sneha", "riya"], ["arjun", "rahul"], ["kavya", "riya"],
]

POSTS = [
    ["riya", "Just finished the BFS module for our campus app. Shortest chain works!"],
    ["karan", "Robotics club is recruiting first-years. DM me."],
    ["amit", "Anyone up for a DSA study group before the mid-sems?"],
    ["sneha", "Trying edge detection with OpenCV this weekend."],
    ["neha", "Solved my 200th graph problem today."],
]


def main():
    if os.path.exists(storage.DATA_FILE) and "--reset" not in sys.argv:
        print("Data already exists, so nothing was changed.")
        print("To wipe it and reload the sample students, run:  python seed_data.py --reset")
        return
    net = CampusNetwork()
    for s in STUDENTS:
        net.signup(s[0], "pass123", s[1], s[2], s[3], s[4], s[5])
    for pair in CONNECTIONS:
        net.send_request(pair[0], pair[1])
        net.accept_request(pair[1], pair[0])
    net.send_request("neha", "amit")         # one pending request for the demo
    for p in POSTS:
        net.create_post(p[0], p[1])
    net.create_post("karan", "Our line-follower bot is finally stable. PID tuning took a week!",
                    "sample_robot.jpg")                  # a picture post (post 6)
    # some likes, so "Trending in your network" has something to rank
    for liker in ["amit", "neha", "kavya", "sneha"]:
        net.toggle_like(liker, 1)                        # Riya's BFS post
    for liker in ["riya", "neha", "amit"]:
        net.toggle_like(liker, 6)                        # Karan's robot post
    net.toggle_like("riya", 4)                           # Sneha's OpenCV post
    net.add_comment(3, "riya", "Count me in!")
    net.add_comment(3, "amit", "Great, Saturday 4 PM?", 1)
    net.add_comment(3, "riya", "Works for me.", 2)
    storage.save(net)
    print("Sample data saved for", len(STUDENTS), "students.")


if __name__ == "__main__":
    main()
