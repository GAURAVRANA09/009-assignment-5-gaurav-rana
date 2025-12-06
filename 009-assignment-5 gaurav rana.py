# ---------------------------------------------------------
# SIMPLE HOSPITAL APPOINTMENT & TRIAGE SYSTEM
# ---------------------------------------------------------

import heapq

# ---------------- Patient (Hash Table Entry) ----------------
class Patient:
    def __init__(self, pid, name, age):
        self.pid = pid
        self.name = name
        self.age = age

# ---------------- Linked List Slot Node ---------------------
class SlotNode:
    def __init__(self, slotId):
        self.slotId = slotId
        self.status = "FREE"
        self.next = None

# ---------------- Doctor (Linked List Schedule) --------------
class Doctor:
    def __init__(self, did, name):
        self.did = did
        self.name = name
        self.head = None

    def addSlot(self, slotId):
        node = SlotNode(slotId)
        node.next = self.head
        self.head = node

    def getFreeSlot(self):
        cur = self.head
        while cur:
            if cur.status == "FREE":
                return cur
            cur = cur.next
        return None

# ---------------- Circular Queue (Routine Appointments) ------
class CircularQueue:
    def __init__(self, size=5):
        self.size = size
        self.arr = [None] * size
        self.f = -1
        self.r = -1

    def isFull(self):
        return (self.r + 1) % self.size == self.f

    def isEmpty(self):
        return self.f == -1

    def enqueue(self, x):
        if self.isFull(): return False
        if self.isEmpty(): self.f = self.r = 0
        else: self.r = (self.r + 1) % self.size
        self.arr[self.r] = x
        return True

    def dequeue(self):
        if self.isEmpty(): return None
        x = self.arr[self.f]
        if self.f == self.r:
            self.f = self.r = -1
        else:
            self.f = (self.f + 1) % self.size
        return x

# ---------------- Emergency Triage (Min Heap) -----------------
class EmergencyTriage:
    def __init__(self):
        self.heap = []

    def add(self, pid, severity):
        heapq.heappush(self.heap, (severity, pid))

    def pop(self):
        if not self.heap: return None
        return heapq.heappop(self.heap)

# ---------------- Undo Stack ---------------------------------
class UndoStack:
    def __init__(self):
        self.st = []

    def push(self, x): self.st.append(x)
    def pop(self): return self.st.pop() if self.st else None

# ---------------- Main Hospital System -----------------------
class HospitalSystem:
    def __init__(self):
        self.patients = {}          # hash table
        self.doctors = {}
        self.queue = CircularQueue()
        self.triage = EmergencyTriage()
        self.undo = UndoStack()

    # Register patient
    def registerPatient(self, pid, name, age):
        self.patients[pid] = Patient(pid, name, age)
        self.undo.push(("DEL_PAT", pid))
        print("Patient registered.")

    # Add doctor and slot
    def addDoctor(self, did, name):
        self.doctors[did] = Doctor(did, name)

    def addSlot(self, did, slotId):
        self.doctors[did].addSlot(slotId)

    # Book routine
    def bookRoutine(self, pid, did):
        if pid not in self.patients:
            print("Invalid patient.")
            return
        slot = self.doctors[did].getFreeSlot()
        if not slot:
            print("No free slot.")
            return

        if self.queue.enqueue((pid, did, slot.slotId)):
            slot.status = "BOOKED"
            self.undo.push(("CANCEL_ROUTINE", (pid, did, slot)))
            print("Routine booked.")
        else:
            print("Queue full.")

    # Add emergency
    def addEmergency(self, pid, severity):
        self.triage.add(pid, severity)
        self.undo.push(("CANCEL_EMER", (pid, severity)))
        print("Emergency added.")

    # Serve patient
    def serve(self):
        emer = self.triage.pop()
        if emer:
            sev, pid = emer
            print("Served emergency:", pid)
            return

        routine = self.queue.dequeue()
        if routine:
            pid, did, slotId = routine
            print("Served routine:", pid)
            return

        print("No patients.")

    # Undo last action
    def undoLast(self):
        act = self.undo.pop()
        if not act:
            print("Nothing to undo.")
            return

        t = act[0]
        data = act[1]

        if t == "DEL_PAT":
            self.patients.pop(data, None)
            print("Undo: Removed patient.")

        elif t == "CANCEL_ROUTINE":
            pid, did, slot = data
            slot.status = "FREE"
            print("Undo: Routine cancelled.")

        elif t == "CANCEL_EMER":
            pid, sev = data
            self.triage.heap = [(s, p) for (s, p) in self.triage.heap if not (s == sev and p == pid)]
            heapq.heapify(self.triage.heap)
            print("Undo: Emergency removed.")

# ---------------- SAMPLE (Remove during submission) ----------
if __name__ == "__main__":
    h = HospitalSystem()

    h.addDoctor(1, "Dr. A")
    h.addSlot(1, 101)
    h.addSlot(1, 102)

    h.registerPatient(1, "Rohan", 25)
    h.bookRoutine(1, 1)

    h.addEmergency(1, 2)
    h.serve()
    h.undoLast()
