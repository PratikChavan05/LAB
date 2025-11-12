import java.util.*;
import java.util.concurrent.*;

public class sync
{

    static class PC {
        int size = 5;
        int[] buffer = new int[size];
        int in = 0, out = 0;

        Semaphore mutex = new Semaphore(1);
        Semaphore empty = new Semaphore(size);
        Semaphore full = new Semaphore(0);

        public void runDemo(int count) {
            Thread P = new Thread(() -> {
                try {
                    for (int i = 1; i <= count; i++) {
                        if(empty.availablePermits()==0){
                            System.out.println("Producer waiting");
                        }
                        empty.acquire(); // wait for empty slot
                        mutex.acquire(); // lock buffer access

                        buffer[in] = i;
                        System.out.println("Producer produced: " + i);
                        in = (in + 1) % size; // move circularly

                        mutex.release();
                        full.release(); // signal item available
                        Thread.sleep(400);
                    }
                } catch (InterruptedException e) {
                    System.out.println("P Error");
                }
            });

            Thread C = new Thread(() -> {
                try {
                    for (int i = 1; i <= count; i++) {
                        full.acquire(); // wait for available item
                        mutex.acquire(); // lock buffer access

                        int it = buffer[out];
                        System.out.println("Consumer consumed: " + it);
                        out = (out + 1) % size; // move circularly

                        mutex.release();
                        empty.release(); // signal empty slot
                        Thread.sleep(400);
                    }
                } catch (InterruptedException e) {
                    System.out.println("C Error");
                }
            });

            P.start();
            C.start();

            try {
                P.join();
                C.join();
            } catch (Exception e) {
                System.out.println("Error in Join");
            }
        }
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.println("Enter 1 to run Producer-Consumer demo:");
        int choice = sc.nextInt();

        if (choice == 1) {
            new PC().runDemo(12);
        } else {
            System.out.println("Bye Bye!!!");
        }
        sc.close();
    }
}
