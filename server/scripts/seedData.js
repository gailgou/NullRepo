const mongoose = require('mongoose');
const dotenv = require('dotenv');

dotenv.config();

const User = require('../models/User');
const Organization = require('../models/Organization');
const Activity = require('../models/Activity');
const Donation = require('../models/Donation');
const Need = require('../models/Need');
const Announcement = require('../models/Announcement');

const seedData = async () => {
  try {
    await mongoose.connect(process.env.MONGODB_URI, {
      useNewUrlParser: true,
      useUnifiedTopology: true,
    });

    console.log('开始清除旧数据...');
    await User.deleteMany({});
    await Organization.deleteMany({});
    await Activity.deleteMany({});
    await Donation.deleteMany({});
    await Need.deleteMany({});
    await Announcement.deleteMany({});
    console.log('旧数据清除完成');

    console.log('开始创建测试账号...');

    const admin = new User({
      username: 'admin',
      password: 'admin123456',
      email: 'admin@gongyi.com',
      phone: '13800138000',
      realName: '系统管理员',
      role: 'admin',
      status: 'active'
    });
    await admin.save();

    const volunteer1 = new User({
      username: 'volunteer1',
      password: 'volunteer123',
      email: 'volunteer1@gongyi.com',
      phone: '13800138001',
      realName: '张三',
      role: 'volunteer',
      status: 'active',
      skills: ['急救', '护理', '心理咨询'],
      totalHours: 0,
      activitiesCount: 0
    });
    await volunteer1.save();

    const volunteer2 = new User({
      username: 'volunteer2',
      password: 'volunteer123',
      email: 'volunteer2@gongyi.com',
      phone: '13800138002',
      realName: '李四',
      role: 'volunteer',
      status: 'active',
      skills: ['教学辅导', '电脑操作'],
      totalHours: 0,
      activitiesCount: 0
    });
    await volunteer2.save();

    const orgAdmin1 = new User({
      username: 'org1',
      password: 'org123456',
      email: 'org1@gongyi.com',
      phone: '13800138010',
      realName: '王主任',
      role: 'organization',
      status: 'active'
    });
    await orgAdmin1.save();

    const orgAdmin2 = new User({
      username: 'org2',
      password: 'org123456',
      email: 'org2@gongyi.com',
      phone: '13800138011',
      realName: '李主任',
      role: 'organization',
      status: 'active'
    });
    await orgAdmin2.save();

    console.log('用户账号创建完成');

    console.log('开始创建公益组织...');

    const org1 = new Organization({
      name: '阳光志愿者协会',
      description: '阳光志愿者协会成立于2010年，是一家致力于社区服务和公益事业的非营利性组织。我们关注老年人关爱、儿童教育、环境保护等领域，致力于传播志愿服务精神，促进社会和谐发展。',
      contactPerson: '王主任',
      contactPhone: '13800138010',
      contactEmail: 'org1@gongyi.com',
      address: '北京市朝阳区阳光路100号',
      website: 'http://www.yangguang.org',
      certification: ['组织机构代码证', '税务登记证', '公益组织资质证书'],
      status: 'approved',
      admin: orgAdmin1._id,
      totalActivities: 0,
      totalVolunteers: 0
    });
    await org1.save();

    await User.findByIdAndUpdate(orgAdmin1._id, { organization: org1._id });

    const org2 = new Organization({
      name: '爱心基金会',
      description: '爱心基金会专注于贫困地区儿童教育援助、医疗救助和灾害救援等公益事业。我们相信每一份爱心都能改变世界，欢迎更多爱心人士加入我们的行列。',
      contactPerson: '李主任',
      contactPhone: '13800138011',
      contactEmail: 'org2@gongyi.com',
      address: '上海市浦东新区爱心路200号',
      website: 'http://www.aixin.org',
      certification: ['基金会法人登记证书', '公益性捐赠税前扣除资格'],
      status: 'approved',
      admin: orgAdmin2._id,
      totalActivities: 0,
      totalVolunteers: 0
    });
    await org2.save();

    await User.findByIdAndUpdate(orgAdmin2._id, { organization: org2._id });

    console.log('公益组织创建完成');

    console.log('开始创建示例活动...');

    const today = new Date();
    const nextWeek = new Date(today.getTime() + 7 * 24 * 60 * 60 * 1000);
    const twoWeeksLater = new Date(today.getTime() + 14 * 24 * 60 * 60 * 1000);

    const activity1 = new Activity({
      title: '敬老院关爱活动',
      description: '前往阳光敬老院看望老人，陪伴聊天、帮忙打扫卫生、表演节目等，给老人们送去温暖和关怀。',
      organization: org1._id,
      organizer: orgAdmin1._id,
      location: '北京市朝阳区阳光敬老院',
      startDate: nextWeek,
      endDate: nextWeek,
      deadline: new Date(nextWeek.getTime() - 2 * 24 * 60 * 60 * 1000),
      maxParticipants: 20,
      currentParticipants: 0,
      requiredSkills: ['沟通能力', '耐心细致'],
      category: '敬老关爱',
      status: 'recruiting',
      isPublic: true,
      contactPerson: '王主任',
      contactPhone: '13800138010'
    });
    await activity1.save();

    const activity2 = new Activity({
      title: '社区环境清洁日',
      description: '组织志愿者对社区公共区域进行清洁打扫，清除卫生死角，宣传环保知识，共建美好家园。',
      organization: org1._id,
      organizer: orgAdmin1._id,
      location: '北京市朝阳区阳光社区',
      startDate: twoWeeksLater,
      endDate: twoWeeksLater,
      deadline: new Date(twoWeeksLater.getTime() - 3 * 24 * 60 * 60 * 1000),
      maxParticipants: 30,
      currentParticipants: 0,
      requiredSkills: ['环保意识', '团队协作'],
      category: '环境保护',
      status: 'recruiting',
      isPublic: true,
      contactPerson: '王主任',
      contactPhone: '13800138010'
    });
    await activity2.save();

    const activity3 = new Activity({
      title: '贫困山区支教活动',
      description: '前往云南省贫困山区小学进行为期一周的支教活动，为孩子们带去知识和欢乐。',
      organization: org2._id,
      organizer: orgAdmin2._id,
      location: '云南省丽江市宁蒗县',
      startDate: new Date(today.getTime() + 30 * 24 * 60 * 60 * 1000),
      endDate: new Date(today.getTime() + 37 * 24 * 60 * 60 * 1000),
      deadline: new Date(today.getTime() + 20 * 24 * 60 * 60 * 1000),
      maxParticipants: 15,
      currentParticipants: 0,
      requiredSkills: ['教学经验', '吃苦耐劳'],
      category: '教育援助',
      status: 'recruiting',
      isPublic: true,
      contactPerson: '李主任',
      contactPhone: '13800138011'
    });
    await activity3.save();

    console.log('示例活动创建完成');

    console.log('开始创建示例捐赠...');

    const donation1 = new Donation({
      title: '图书捐赠',
      description: '捐赠儿童读物50本，用于山区支教活动。',
      type: 'material',
      organization: org2._id,
      donor: volunteer1._id,
      donorName: '张三',
      contactPhone: '13800138001',
      items: [
        { name: '儿童读物', quantity: 30, unit: '本', description: '适合6-12岁儿童阅读的故事书' },
        { name: '教辅书籍', quantity: 20, unit: '本', description: '小学语数外辅导教材' }
      ],
      method: 'offline',
      status: 'received',
      isPublic: true,
      receivedBy: orgAdmin2._id,
      receivedAt: today
    });
    await donation1.save();

    console.log('示例捐赠创建完成');

    console.log('开始创建示例帮扶需求...');

    const need1 = new Need({
      title: '希望获得课外辅导',
      description: '我是一名六年级学生，数学成绩不太好，希望能有志愿者哥哥姐姐帮助我辅导数学。',
      category: '教育辅导',
      publisher: volunteer1._id,
      contactPerson: '小明',
      contactPhone: '13900139001',
      location: '北京市海淀区',
      urgency: 'medium',
      status: 'published',
      isPublic: true
    });
    await need1.save();

    const need2 = new Need({
      title: '独居老人需要陪伴',
      description: '社区有一位80岁的独居老人，子女都在外地，希望能有志愿者定期看望陪伴。',
      category: '敬老关爱',
      publisher: volunteer2._id,
      contactPerson: '社区工作人员',
      contactPhone: '13900139002',
      location: '北京市朝阳区阳光社区',
      urgency: 'high',
      status: 'matched',
      matchedOrganization: org1._id,
      matchedBy: admin._id,
      matchedAt: today,
      isPublic: true
    });
    await need2.save();

    console.log('示例帮扶需求创建完成');

    console.log('开始创建示例公示...');

    const announcement1 = new Announcement({
      title: '2024年第一季度捐赠物资公示',
      content: '阳光志愿者协会2024年第一季度共收到社会各界爱心捐赠物资共计：图书120本，文具300件，衣物50件。所有物资已全部发放到有需要的人群手中。感谢各位爱心人士的支持！',
      type: 'donation',
      organization: org1._id,
      author: orgAdmin1._id,
      relatedDonation: donation1._id,
      status: 'published',
      isPublic: true,
      viewCount: 0,
      publishedAt: today
    });
    await announcement1.save();

    const announcement2 = new Announcement({
      title: '敬老院关爱活动圆满结束',
      content: '2024年3月15日，阳光志愿者协会组织了20名志愿者前往阳光敬老院开展关爱活动。志愿者们为老人们表演了精彩的节目，陪伴老人们聊天，帮忙打扫卫生。活动取得了圆满成功，感谢所有参与的志愿者！',
      type: 'activity',
      organization: org1._id,
      author: orgAdmin1._id,
      relatedActivity: activity1._id,
      status: 'published',
      isPublic: true,
      viewCount: 0,
      publishedAt: today
    });
    await announcement2.save();

    console.log('示例公示创建完成');

    console.log('\n========== 数据初始化完成 ==========');
    console.log('\n测试账号信息：');
    console.log('\n【管理员账号】');
    console.log('  用户名: admin');
    console.log('  密码: admin123456');
    console.log('  邮箱: admin@gongyi.com');
    
    console.log('\n【志愿者账号1】');
    console.log('  用户名: volunteer1');
    console.log('  密码: volunteer123');
    console.log('  邮箱: volunteer1@gongyi.com');
    console.log('  姓名: 张三');
    
    console.log('\n【志愿者账号2】');
    console.log('  用户名: volunteer2');
    console.log('  密码: volunteer123');
    console.log('  邮箱: volunteer2@gongyi.com');
    console.log('  姓名: 李四');
    
    console.log('\n【公益组织账号1】');
    console.log('  用户名: org1');
    console.log('  密码: org123456');
    console.log('  邮箱: org1@gongyi.com');
    console.log('  组织名称: 阳光志愿者协会');
    
    console.log('\n【公益组织账号2】');
    console.log('  用户名: org2');
    console.log('  密码: org123456');
    console.log('  邮箱: org2@gongyi.com');
    console.log('  组织名称: 爱心基金会');
    
    console.log('\n=======================================\n');

    await mongoose.disconnect();
    console.log('数据库连接已关闭');
    process.exit(0);
  } catch (error) {
    console.error('数据初始化失败:', error);
    await mongoose.disconnect();
    process.exit(1);
  }
};

seedData();
