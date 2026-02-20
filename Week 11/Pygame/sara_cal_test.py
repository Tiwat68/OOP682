import pygame
pygame.init()

screen = pygame.display.set_mode((400, 300))
running = True
clock = pygame.time.Clock()

# โหลดรูป Sprite Sheet
sara_sheet = pygame.image.load("Sara/sara-cal1.png")

# --- 1. ตัดรูปเฟรมแอนิเมชั่นออกมาเก็บในลิสต์ ---
# กำหนดขนาดแต่ละเฟรม (ตามที่คุณบอก 32x64)
frame_width = 32
frame_height = 64

# ลิสต์เก็บเฟรมแอนิเมชั่น
animation_frames = []

print(f"Image size: {sara_sheet.get_size()}")

# สมมติว่าในรูป sara-cal1.png มีตัวละคร 4 ท่าเดิน เรียงกันในแนวนอน
# x_offset คือตำแหน่งเริ่มต้นของแต่ละเฟรมในแนวนอน
# สมมติว่ามีแค่ 2 เฟรมในแนวนอน
for i in range(2): 
    x_offset = i * frame_width
    frame = sara_sheet.subsurface(pygame.Rect(x_offset, 0, frame_width, frame_height))
    animation_frames.append(frame)
# --- 2. สร้างตัวแปรสำหรับแอนิเมชั่น ---
current_frame_index = 0  # index ของเฟรมปัจจุบันที่กำลังแสดง
animation_speed = 0.1    # ความเร็วในการเปลี่ยนเฟรม (ยิ่งน้อยยิ่งช้า)
frame_counter = 0.0      # ตัวนับเพื่อเปลี่ยนเฟรม

# ตัวแปรตำแหน่ง (จากโค้ดเดิม)
sara_x = 350
sara_y = 50
walk_speed = -2 # ความเร็วในการเดิน

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
    # อัปเดตตำแหน่ง (ให้เดินไปเรื่อยๆ)
    sara_x += walk_speed
    if sara_x > 400:
        sara_x = -frame_width # ให้กลับไปเริ่มซ้ายใหม่เมื่อทะลุจอ

    # --- 3. อัปเดตเฟรมแอนิเมชั่น ---
    frame_counter += animation_speed # เพิ่มค่าตัวนับ
    if frame_counter >= len(animation_frames): # ถ้าตัวนับเกินจำนวนเฟรมทั้งหมด
        frame_counter = 0.0 # ให้กลับไปเริ่มที่เฟรมแรก

    current_frame_index = int(frame_counter) # แปลงเป็นจำนวนเต็มเพื่อใช้เป็น index
    
    # ดึงเฟรมปัจจุบันที่จะแสดง
    current_sara_image = animation_frames[current_frame_index]

    screen.fill((255, 255, 255))
    
    # วาดรูปเฟรมแอนิเมชั่นปัจจุบันที่ตำแหน่ง (sara_x, sara_y)
    screen.blit(current_sara_image, (sara_x, sara_y))
    
    # แสดงค่า FPS (จากโค้ดเดิม)
    font = pygame.font.SysFont("Arial", 30)
    text = font.render(f"{clock.get_fps():.2f}", True, (0, 0, 0))
    screen.blit(text, (300, 230))
    
    clock.tick(60)
    pygame.display.update()

pygame.quit()