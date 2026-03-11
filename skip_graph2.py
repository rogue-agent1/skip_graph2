#!/usr/bin/env python3
"""Concurrent Skip List — lock-free-inspired thread-safe sorted map."""
import threading, random

class Node:
    def __init__(self, key, val, level):
        self.key, self.val = key, val
        self.next = [None] * (level + 1)
        self.lock = threading.Lock()

class ConcurrentSkipList:
    MAX_LEVEL = 16
    def __init__(self):
        self.head = Node(float('-inf'), None, self.MAX_LEVEL)
        self.level = 0; self.lock = threading.Lock()
    def _random_level(self):
        lvl = 0
        while random.random() < 0.5 and lvl < self.MAX_LEVEL: lvl += 1
        return lvl
    def get(self, key):
        curr = self.head
        for i in range(self.level, -1, -1):
            while curr.next[i] and curr.next[i].key < key: curr = curr.next[i]
        curr = curr.next[0]
        return curr.val if curr and curr.key == key else None
    def put(self, key, val):
        update = [None] * (self.MAX_LEVEL + 1); curr = self.head
        for i in range(self.level, -1, -1):
            while curr.next[i] and curr.next[i].key < key: curr = curr.next[i]
            update[i] = curr
        curr = curr.next[0]
        if curr and curr.key == key:
            with curr.lock: curr.val = val
            return
        lvl = self._random_level()
        with self.lock:
            if lvl > self.level:
                for i in range(self.level + 1, lvl + 1): update[i] = self.head
                self.level = lvl
        node = Node(key, val, lvl)
        for i in range(lvl + 1):
            node.next[i] = update[i].next[i]; update[i].next[i] = node
    def range_scan(self, lo, hi):
        curr = self.head
        for i in range(self.level, -1, -1):
            while curr.next[i] and curr.next[i].key < lo: curr = curr.next[i]
        curr = curr.next[0]; result = []
        while curr and curr.key <= hi:
            if curr.key >= lo: result.append((curr.key, curr.val))
            curr = curr.next[0]
        return result

if __name__ == "__main__":
    sl = ConcurrentSkipList()
    for i in range(20): sl.put(i * 2, f"val-{i*2}")
    print(f"Get 10: {sl.get(10)}")
    print(f"Range [8,16]: {sl.range_scan(8, 16)}")
    # Concurrent test
    def writer(start):
        for i in range(100): sl.put(start + i, f"t-{start}-{i}")
    threads = [threading.Thread(target=writer, args=(i*100,)) for i in range(4)]
    for t in threads: t.start()
    for t in threads: t.join()
    print(f"After concurrent writes, get 250: {sl.get(250)}")
