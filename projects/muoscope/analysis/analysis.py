import sys
import struct
import matplotlib.pyplot as plt
import numpy as np


class Event:
    def read(self, input, size):
        self.laser = 0
        self.start = 0
        self.time_bins = []
        self.multiplicity = 0
        for time_bin in range(size):
            data = input.read(16)
            if not data:
                return False

            rpc, time = struct.unpack("QQ", data)

            self.time_bins.append((rpc, time >> 2))

            if time_bin == 0:
                self.laser = time & 1
                self.start = time >> 2

            for i in range(64):
                if rpc >> i & 1 == 0:
                    continue
                self.multiplicity += 1

        return True


class Analysis:
    def __init__(self):
        self.clock_s = 0
        self.clock_ns = 0
        self.counter = [0, 0]
        self.start = [0, 0]
        self.interval = [[] for _ in range(2)]
        self.multiplicity = [[] for _ in range(2)]
        self.timing = [[[] for _ in range(4)] for _ in range(2)]

    def process_event(self, event):
        self.counter[event.laser] += 1

        if self.start[event.laser] > 0:
            self.interval[event.laser].append((event.start - self.start[event.laser]) * 5 // 1000000000)
        self.start[event.laser] = event.start

        self.multiplicity[event.laser].append(event.multiplicity)

        for rpc, time in event.time_bins:
            time = time - event.start
            ns = [0] * 4
            for i in range(64):
                if rpc >> i & 1 == 0:
                    continue
                layer = i // 16
                strip = i % 16
                ns[layer] += 1

            if ns[0] > 0:
                self.timing[event.laser][0].append(time)

            if ns[1] > 0:
                self.timing[event.laser][1].append(time)

            if ns[2] > 0:
                self.timing[event.laser][2].append(time)

            if ns[3] > 0:
                self.timing[event.laser][3].append(time)

    def run(self, input, size):
        with open(input, "rb") as f:
            header = f.read(16)
            self.clock_s, self.clock_ns = struct.unpack("QQ", header)
            event = Event()
            while event.read(f, size):
                self.process_event(event)

    def show_results(self, prefix):
        print(self.counter)

        print(len(self.multiplicity[0]), min(self.multiplicity[0]), max(self.multiplicity[0]))
        print(len(self.multiplicity[1]), min(self.multiplicity[1]), max(self.multiplicity[1]))

        fig = plt.figure(figsize=[10, 3], dpi=200, constrained_layout=True)

        ax = fig.add_subplot()

        labels = [
            f"without laser ({len(self.multiplicity[0])} events)",
            f"with laser ({len(self.multiplicity[1])} events)",
        ]

        bins = range(-1, 501, 1)

        h, b = np.histogram(self.multiplicity[0], bins=bins)
        ax.step(b[:-1], h / len(self.multiplicity[0]) * 100, where="post")

        h, b = np.histogram(self.multiplicity[1], bins=bins)
        ax.step(b[:-1], h / len(self.multiplicity[1]) * 100, where="post")

        ax.set_ylim(0, 30)
        ax.grid(True)
        ax.legend(labels)
        ax.set_xlabel("number of activated strips")
        ax.set_ylabel("%")

        fig.savefig(prefix + "_multiplicity.pdf")
        plt.show()

        print(len(self.interval[0]), min(self.interval[0]), max(self.interval[0]))
        print(len(self.interval[1]), min(self.interval[1]), max(self.interval[1]))

        fig = plt.figure(figsize=[10, 3], dpi=200, constrained_layout=True)

        ax = fig.add_subplot()

        labels = [
            f"without laser ({len(self.interval[0])} intervals)",
            f"with laser ({len(self.interval[1])} intervals)",
        ]

        bins = range(-1, 51, 1)

        h, b = np.histogram(self.interval[0], bins=bins)
        ax.step(b[:-1], h / len(self.interval[0]) * 100, where="post")

        h, b = np.histogram(self.interval[1], bins=bins)
        ax.step(b[:-1], h / len(self.interval[1]) * 100, where="post")

        ax.set_ylim(0, 100)
        ax.grid(True)
        ax.legend(labels)
        ax.set_xlabel("time interval between events, s")
        ax.set_ylabel("%")

        fig.savefig(prefix + "_interval.pdf")
        plt.show()

        print(len(self.timing[0][0]), len(self.timing[0][1]), len(self.timing[0][2]), len(self.timing[0][3]))

        fig = plt.figure(figsize=[10, 3], dpi=200, constrained_layout=True)

        ax = fig.add_subplot()

        labels = ["A Strips", "B Strips", "C Strips", "D Strips"]

        bins = range(-1, 251, 1)

        h, b = np.histogram(self.timing[0][0], bins=bins)
        ax.step(b[:-1] * 5, h / self.counter[0] * 100, where="post")

        h, b = np.histogram(self.timing[0][1], bins=bins)
        ax.step(b[:-1] * 5, h / self.counter[0] * 100, where="post")

        h, b = np.histogram(self.timing[0][2], bins=bins)
        ax.step(b[:-1] * 5, h / self.counter[0] * 100, where="post")

        h, b = np.histogram(self.timing[0][3], bins=bins)
        ax.step(b[:-1] * 5, h / self.counter[0] * 100, where="post")

        ax.set_ylim(0, 100)
        ax.grid(True)
        ax.legend(labels)
        ax.set_xlabel("time after trigger, ns")
        ax.set_ylabel("%")

        fig.savefig(prefix + "_timing_without_laser.pdf")
        plt.show()

        print(len(self.timing[1][0]), len(self.timing[1][1]), len(self.timing[1][2]), len(self.timing[1][3]))

        fig = plt.figure(figsize=[10, 3], dpi=200, constrained_layout=True)

        ax = fig.add_subplot()

        labels = ["A Strips", "B Strips", "C Strips", "D Strips"]

        bins = range(-1, 251, 1)

        h, b = np.histogram(self.timing[1][0], bins=bins)
        ax.step(b[:-1] * 5, h / self.counter[1] * 100, where="post")

        h, b = np.histogram(self.timing[1][1], bins=bins)
        ax.step(b[:-1] * 5, h / self.counter[1] * 100, where="post")

        h, b = np.histogram(self.timing[1][2], bins=bins)
        ax.step(b[:-1] * 5, h / self.counter[1] * 100, where="post")

        h, b = np.histogram(self.timing[1][3], bins=bins)
        ax.step(b[:-1] * 5, h / self.counter[1] * 100, where="post")

        ax.set_ylim(0, 100)
        ax.grid(True)
        ax.legend(labels)
        ax.set_xlabel("time after trigger, ns")
        ax.set_ylabel("%")

        fig.savefig(prefix + "_timing_with_laser.pdf")
        plt.show()


if len(sys.argv) < 2 or len(sys.argv) > 3:
    print("Usage: time_analysis.py input_file [output_prefix]")
    sys.exit(1)

input_file = sys.argv[1]

if len(sys.argv) > 2:
    output_prefix = sys.argv[2]
else:
    output_prefix = "analysis"

size = 250

analysis = Analysis()
analysis.run(input_file, size)
analysis.show_results(output_prefix)
