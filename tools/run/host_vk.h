/* host_vk.h : for host.c built with -DVK -lvulkan: cores that draw with Vulkan. There is no window; the picture the core hands over is copied back.
   Needs a Vulkan driver (Mesa's llvmpipe is enough) and libretro_vulkan.h, libretro.h from libretro-common beside this file. */
#include <vulkan/vulkan.h>
#include <pthread.h>
#include "libretro_vulkan.h" /* libretro-common, MIT; it includes libretro.h: -Itools/run */
static const struct retro_hw_render_context_negotiation_interface_vulkan* vk_neg;
static struct retro_hw_render_interface_vulkan vk_if; static VkInstance vk_i; static VkPhysicalDevice vk_g; static VkDevice vk_d; static VkQueue vk_q; static u32 vk_qf;
static pthread_mutex_t vk_lock=PTHREAD_MUTEX_INITIALIZER;
static struct retro_vulkan_image vk_img; static int vk_have; static VkSemaphore vk_wait[8]; static u32 vk_nwait; static VkCommandBuffer vk_their[64]; static u32 vk_ntheir; static VkSemaphore vk_signal;
static VkCommandPool vk_pool; static VkCommandBuffer vk_cmd; static VkFence vk_fence; static VkBuffer vk_buf; static VkDeviceMemory vk_mem; static void* vk_map; static size_t vk_size;
#define VKOK(x) do { VkResult r_=(x); if (r_) { fprintf(stderr,"Vulkan error %d at line %d\n",r_,__LINE__); exit(2); } } while (0)
static void vk_set_image(void* h,const struct retro_vulkan_image* im,u32 n,const VkSemaphore* s,u32 fam) { (void)h; (void)fam; if (im) { vk_img=*im; vk_have=1; } vk_nwait=n>8?8:n; for (u32 i=0;i<vk_nwait;i++) vk_wait[i]=s[i]; }
static u32 vk_index(void* h) { (void)h; return 0; }
static u32 vk_mask(void* h) { (void)h; return 1; }
static void vk_commands(void* h,u32 n,const VkCommandBuffer* c) { (void)h; vk_ntheir=n>64?64:n; memcpy(vk_their,c,vk_ntheir*sizeof *c); }
static void vk_wait_index(void* h) { (void)h; pthread_mutex_lock(&vk_lock); vkQueueWaitIdle(vk_q); pthread_mutex_unlock(&vk_lock); }
static void vk_lock_(void* h) { (void)h; pthread_mutex_lock(&vk_lock); }
static void vk_unlock_(void* h) { (void)h; pthread_mutex_unlock(&vk_lock); }
static void vk_set_signal(void* h,VkSemaphore s) { (void)h; vk_signal=s; }
static VkInstance vk_wrap_instance(void* o,const VkInstanceCreateInfo* ci) { (void)o; VkInstance i=0; return vkCreateInstance(ci,0,&i)?0:i; }
static VkDevice vk_wrap_device(VkPhysicalDevice g,void* o,const VkDeviceCreateInfo* ci) { (void)o; VkDevice d=0; return vkCreateDevice(g,ci,0,&d)?0:d; }
static void vk_start(void) {
	VkApplicationInfo app={VK_STRUCTURE_TYPE_APPLICATION_INFO,0,"host",1,"host",1,VK_API_VERSION_1_1}; const VkApplicationInfo* a=&app; if (vk_neg&&vk_neg->get_application_info&&vk_neg->get_application_info()) a=vk_neg->get_application_info();
	if (vk_neg&&vk_neg->interface_version>=2&&vk_neg->create_instance) vk_i=vk_neg->create_instance(vkGetInstanceProcAddr,a,vk_wrap_instance,0);
	if (!vk_i) { VkInstanceCreateInfo ci={VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO,0,0,a}; VKOK(vkCreateInstance(&ci,0,&vk_i)); }
	u32 n=1; vkEnumeratePhysicalDevices(vk_i,&n,&vk_g); if (!vk_g) { fprintf(stderr,"no Vulkan device (VK_ICD_FILENAMES?)\n"); exit(2); }
	struct retro_vulkan_context c={0}; int ok=0;
	if (vk_neg&&vk_neg->interface_version>=2&&vk_neg->create_device2) ok=vk_neg->create_device2(&c,vk_i,vk_g,0,vkGetInstanceProcAddr,vk_wrap_device,0);
	else if (vk_neg&&vk_neg->create_device) { static const VkPhysicalDeviceFeatures none; ok=vk_neg->create_device(&c,vk_i,vk_g,0,vkGetInstanceProcAddr,0,0,0,0,&none); }
	if (ok) { vk_d=c.device; vk_q=c.queue; vk_qf=c.queue_family_index; if (c.gpu) vk_g=c.gpu; }
	else { float pr=1; VkDeviceQueueCreateInfo q={VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO,0,0,0,1,&pr}; VkPhysicalDeviceFeatures f; vkGetPhysicalDeviceFeatures(vk_g,&f); VkDeviceCreateInfo ci={VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO,0,0,1,&q,0,0,0,0,&f}; VKOK(vkCreateDevice(vk_g,&ci,0,&vk_d)); vkGetDeviceQueue(vk_d,0,0,&vk_q); vk_qf=0; }
	vk_if=(struct retro_hw_render_interface_vulkan){RETRO_HW_RENDER_INTERFACE_VULKAN,RETRO_HW_RENDER_INTERFACE_VULKAN_VERSION,&vk_if,vk_i,vk_g,vk_d,vkGetDeviceProcAddr,vkGetInstanceProcAddr,vk_q,vk_qf,vk_set_image,vk_index,vk_mask,vk_commands,vk_wait_index,vk_lock_,vk_unlock_,vk_set_signal};
	VkCommandPoolCreateInfo p={VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO,0,VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT,vk_qf}; VKOK(vkCreateCommandPool(vk_d,&p,0,&vk_pool)); VkCommandBufferAllocateInfo al={VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,0,vk_pool,VK_COMMAND_BUFFER_LEVEL_PRIMARY,1}; VKOK(vkAllocateCommandBuffers(vk_d,&al,&vk_cmd));
	VkFenceCreateInfo fc={VK_STRUCTURE_TYPE_FENCE_CREATE_INFO}; VKOK(vkCreateFence(vk_d,&fc,0,&vk_fence)); }
static void vk_room(size_t need) { if (need<=vk_size) return; vk_size=need; VkBufferCreateInfo b={VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO,0,0,need,VK_BUFFER_USAGE_TRANSFER_DST_BIT}; VKOK(vkCreateBuffer(vk_d,&b,0,&vk_buf)); VkMemoryRequirements r; vkGetBufferMemoryRequirements(vk_d,vk_buf,&r); VkPhysicalDeviceMemoryProperties m; vkGetPhysicalDeviceMemoryProperties(vk_g,&m);
	u32 t=0; for (;t<m.memoryTypeCount;t++) if (r.memoryTypeBits>>t&1&&(m.memoryTypes[t].propertyFlags&(VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT))==(VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)) break;
	VkMemoryAllocateInfo a={VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,0,r.size,t}; VKOK(vkAllocateMemory(vk_d,&a,0,&vk_mem)); VKOK(vkBindBufferMemory(vk_d,vk_buf,vk_mem,0)); VKOK(vkMapMemory(vk_d,vk_mem,0,need,0,&vk_map)); }
/* the picture the core made, as four bytes a point */
static const void* vk_read(unsigned w,unsigned h) { static u32* out; static size_t n; if (!vk_have) return 0; vk_room((size_t)w*h*4); if ((size_t)w*h>n) { n=(size_t)w*h; out=realloc(out,n*4); }
	VkCommandBufferBeginInfo bi={VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO,0,VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT}; VKOK(vkBeginCommandBuffer(vk_cmd,&bi));
	VkImage im=vk_img.create_info.image; VkImageMemoryBarrier b={VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER,0,VK_ACCESS_MEMORY_WRITE_BIT,VK_ACCESS_TRANSFER_READ_BIT,vk_img.image_layout,VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,VK_QUEUE_FAMILY_IGNORED,VK_QUEUE_FAMILY_IGNORED,im,{VK_IMAGE_ASPECT_COLOR_BIT,0,1,0,1}};
	vkCmdPipelineBarrier(vk_cmd,VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,VK_PIPELINE_STAGE_TRANSFER_BIT,0,0,0,0,0,1,&b);
	VkBufferImageCopy r={0,0,0,{VK_IMAGE_ASPECT_COLOR_BIT,0,0,1},{0,0,0},{w,h,1}}; vkCmdCopyImageToBuffer(vk_cmd,im,VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,vk_buf,1,&r);
	b.srcAccessMask=VK_ACCESS_TRANSFER_READ_BIT; b.dstAccessMask=VK_ACCESS_MEMORY_READ_BIT; b.oldLayout=VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL; b.newLayout=vk_img.image_layout; vkCmdPipelineBarrier(vk_cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,0,0,0,0,0,1,&b); VKOK(vkEndCommandBuffer(vk_cmd));
	VkCommandBuffer all[65]; memcpy(all,vk_their,vk_ntheir*sizeof *all); all[vk_ntheir]=vk_cmd; VkPipelineStageFlags st[8]; for (int i=0;i<8;i++) st[i]=VK_PIPELINE_STAGE_ALL_COMMANDS_BIT;
	VkSubmitInfo s={VK_STRUCTURE_TYPE_SUBMIT_INFO,0,vk_nwait,vk_wait,st,vk_ntheir+1,all,vk_signal?1u:0u,&vk_signal}; pthread_mutex_lock(&vk_lock); VKOK(vkQueueSubmit(vk_q,1,&s,vk_fence)); pthread_mutex_unlock(&vk_lock); vk_nwait=0; vk_ntheir=0; vk_signal=0;
	VKOK(vkWaitForFences(vk_d,1,&vk_fence,1,~0ull)); VKOK(vkResetFences(vk_d,1,&vk_fence));
	const u32* p=vk_map; VkFormat f=vk_img.create_info.format;
	for (size_t i=0;i<(size_t)w*h;i++) { u32 c=p[i]; if (f==VK_FORMAT_B8G8R8A8_UNORM||f==VK_FORMAT_B8G8R8A8_SRGB) out[i]=c; else if (f==VK_FORMAT_A2B10G10R10_UNORM_PACK32) out[i]=(c>>2&255)<<16|(c>>12&255)<<8|(c>>22&255); else out[i]=(c&255)<<16|(c&0xff00)|(c>>16&255); }
	return out; }
